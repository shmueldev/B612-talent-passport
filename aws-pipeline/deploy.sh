#!/bin/bash
# =============================================================
# B612 Talent Passport Analytics — AWS Deploy
# Arquitectura: EventBridge Scheduler → Step Functions
#               → Lambda (Extract) → S3 raw/
#               → Glue Job Spark   → S3 curated/kpis/
# Region: us-east-1
# =============================================================
set -e

# ─── CONFIGURACIÓN ───────────────────────────────────────────
REGION="us-east-1"
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text --region "$REGION")
PROJECT="b612"
BUCKET_NAME="${PROJECT}-talent-passport-${ACCOUNT_ID}"
LAMBDA_FUNCTION="${PROJECT}-extract"
GLUE_JOB="${PROJECT}-transform-kpis"
SFN_NAME="${PROJECT}-etl-pipeline"
SECRET_NAME="${PROJECT}/db-credentials"

LAMBDA_ROLE_NAME="${PROJECT}-lambda-role"
GLUE_ROLE_NAME="${PROJECT}-glue-role"
SFN_ROLE_NAME="${PROJECT}-sfn-role"
SCHEDULER_ROLE_NAME="${PROJECT}-scheduler-role"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "======================================================"
echo " B612 Talent Passport — AWS Deploy"
echo " Account : $ACCOUNT_ID"
echo " Region  : $REGION"
echo " Bucket  : $BUCKET_NAME"
echo "======================================================"

# ─── CREDENCIALES DE BD (editar antes de ejecutar) ───────────
DB_HOST="YOUR_VPS_HOST_OR_IP"
DB_PORT="5432"
DB_NAME="b612"
DB_USER="YOUR_DB_USER"
DB_PASSWORD="YOUR_DB_PASSWORD"

# Validar que se editaron las credenciales
if [[ "$DB_HOST" == "YOUR_VPS_HOST_OR_IP" ]]; then
  echo "ERROR: Edita las credenciales de BD en deploy.sh antes de ejecutar."
  exit 1
fi

# ─── 1. S3 BUCKET ────────────────────────────────────────────
echo ""
echo "[1/8] Creando bucket S3..."

aws s3api create-bucket \
  --bucket "$BUCKET_NAME" \
  --region "$REGION"

aws s3api put-bucket-versioning \
  --bucket "$BUCKET_NAME" \
  --versioning-configuration Status=Enabled

aws s3api put-public-access-block \
  --bucket "$BUCKET_NAME" \
  --public-access-block-configuration \
    BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true

# raw/ expira a 30 días (datos crudos temporales)
aws s3api put-bucket-lifecycle-configuration \
  --bucket "$BUCKET_NAME" \
  --lifecycle-configuration '{
    "Rules": [{
      "ID": "expire-raw-30d",
      "Status": "Enabled",
      "Filter": {"Prefix": "raw/"},
      "Expiration": {"Days": 30}
    }]
  }'

echo "  ✓ s3://${BUCKET_NAME}"
echo "    raw/        → extracciones diarias (TTL 30d)"
echo "    curated/    → KPIs Parquet (permanente)"
echo "    scripts/    → Glue PySpark"

# ─── 2. SECRETS MANAGER ──────────────────────────────────────
echo ""
echo "[2/8] Guardando credenciales en Secrets Manager..."

aws secretsmanager create-secret \
  --name "$SECRET_NAME" \
  --description "PostgreSQL B612 VPS — solo lectura" \
  --secret-string "{
    \"host\":     \"$DB_HOST\",
    \"port\":     \"$DB_PORT\",
    \"dbname\":   \"$DB_NAME\",
    \"username\": \"$DB_USER\",
    \"password\": \"$DB_PASSWORD\"
  }" \
  --region "$REGION"

SECRET_ARN=$(aws secretsmanager describe-secret \
  --secret-id "$SECRET_NAME" \
  --query ARN --output text --region "$REGION")

echo "  ✓ Secret ARN: $SECRET_ARN"

# ─── 3. IAM ROLES ────────────────────────────────────────────
echo ""
echo "[3/8] Creando roles IAM..."

# ── Lambda role ──
aws iam create-role \
  --role-name "$LAMBDA_ROLE_NAME" \
  --assume-role-policy-document '{
    "Version": "2012-10-17",
    "Statement": [{
      "Effect": "Allow",
      "Principal": {"Service": "lambda.amazonaws.com"},
      "Action": "sts:AssumeRole"
    }]
  }'

aws iam put-role-policy \
  --role-name "$LAMBDA_ROLE_NAME" \
  --policy-name "${PROJECT}-lambda-policy" \
  --policy-document "{
    \"Version\": \"2012-10-17\",
    \"Statement\": [
      {
        \"Effect\": \"Allow\",
        \"Action\": [
          \"s3:PutObject\", \"s3:GetObject\",
          \"s3:HeadObject\", \"s3:ListBucket\"
        ],
        \"Resource\": [
          \"arn:aws:s3:::${BUCKET_NAME}\",
          \"arn:aws:s3:::${BUCKET_NAME}/*\"
        ]
      },
      {
        \"Effect\": \"Allow\",
        \"Action\": \"secretsmanager:GetSecretValue\",
        \"Resource\": \"${SECRET_ARN}\"
      },
      {
        \"Effect\": \"Allow\",
        \"Action\": [
          \"logs:CreateLogGroup\",
          \"logs:CreateLogStream\",
          \"logs:PutLogEvents\"
        ],
        \"Resource\": \"arn:aws:logs:*:*:*\"
      }
    ]
  }"

LAMBDA_ROLE_ARN=$(aws iam get-role \
  --role-name "$LAMBDA_ROLE_NAME" \
  --query Role.Arn --output text)

# ── Glue role ──
aws iam create-role \
  --role-name "$GLUE_ROLE_NAME" \
  --assume-role-policy-document '{
    "Version": "2012-10-17",
    "Statement": [{
      "Effect": "Allow",
      "Principal": {"Service": "glue.amazonaws.com"},
      "Action": "sts:AssumeRole"
    }]
  }'

aws iam attach-role-policy \
  --role-name "$GLUE_ROLE_NAME" \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSGlueServiceRole

aws iam put-role-policy \
  --role-name "$GLUE_ROLE_NAME" \
  --policy-name "${PROJECT}-glue-s3-policy" \
  --policy-document "{
    \"Version\": \"2012-10-17\",
    \"Statement\": [{
      \"Effect\": \"Allow\",
      \"Action\": [
        \"s3:GetObject\", \"s3:PutObject\",
        \"s3:DeleteObject\", \"s3:ListBucket\"
      ],
      \"Resource\": [
        \"arn:aws:s3:::${BUCKET_NAME}\",
        \"arn:aws:s3:::${BUCKET_NAME}/*\"
      ]
    }]
  }"

GLUE_ROLE_ARN=$(aws iam get-role \
  --role-name "$GLUE_ROLE_NAME" \
  --query Role.Arn --output text)

# ── Step Functions role ──
aws iam create-role \
  --role-name "$SFN_ROLE_NAME" \
  --assume-role-policy-document '{
    "Version": "2012-10-17",
    "Statement": [{
      "Effect": "Allow",
      "Principal": {"Service": "states.amazonaws.com"},
      "Action": "sts:AssumeRole"
    }]
  }'

aws iam put-role-policy \
  --role-name "$SFN_ROLE_NAME" \
  --policy-name "${PROJECT}-sfn-policy" \
  --policy-document "{
    \"Version\": \"2012-10-17\",
    \"Statement\": [
      {
        \"Effect\": \"Allow\",
        \"Action\": \"lambda:InvokeFunction\",
        \"Resource\": \"arn:aws:lambda:${REGION}:${ACCOUNT_ID}:function:${LAMBDA_FUNCTION}\"
      },
      {
        \"Effect\": \"Allow\",
        \"Action\": [
          \"glue:StartJobRun\",
          \"glue:GetJobRun\",
          \"glue:BatchStopJobRun\"
        ],
        \"Resource\": \"*\"
      },
      {
        \"Effect\": \"Allow\",
        \"Action\": [
          \"logs:CreateLogGroup\",
          \"logs:CreateLogDelivery\",
          \"logs:PutLogEvents\",
          \"logs:GetLogDelivery\"
        ],
        \"Resource\": \"*\"
      }
    ]
  }"

SFN_ROLE_ARN=$(aws iam get-role \
  --role-name "$SFN_ROLE_NAME" \
  --query Role.Arn --output text)

# ── EventBridge Scheduler role ──
aws iam create-role \
  --role-name "$SCHEDULER_ROLE_NAME" \
  --assume-role-policy-document '{
    "Version": "2012-10-17",
    "Statement": [{
      "Effect": "Allow",
      "Principal": {"Service": "scheduler.amazonaws.com"},
      "Action": "sts:AssumeRole"
    }]
  }'

aws iam put-role-policy \
  --role-name "$SCHEDULER_ROLE_NAME" \
  --policy-name "${PROJECT}-scheduler-policy" \
  --policy-document "{
    \"Version\": \"2012-10-17\",
    \"Statement\": [{
      \"Effect\": \"Allow\",
      \"Action\": \"states:StartExecution\",
      \"Resource\": \"arn:aws:states:${REGION}:${ACCOUNT_ID}:stateMachine:${SFN_NAME}\"
    }]
  }"

SCHEDULER_ROLE_ARN=$(aws iam get-role \
  --role-name "$SCHEDULER_ROLE_NAME" \
  --query Role.Arn --output text)

echo "  ✓ Lambda Role    : $LAMBDA_ROLE_ARN"
echo "  ✓ Glue Role      : $GLUE_ROLE_ARN"
echo "  ✓ SFN Role       : $SFN_ROLE_ARN"
echo "  ✓ Scheduler Role : $SCHEDULER_ROLE_ARN"

# Esperar propagación de roles IAM
echo "  Esperando propagación de roles IAM (15s)..."
sleep 15

# ─── 4. LAMBDA LAYER (pg8000 — driver Python puro) ───────────
echo ""
echo "[4/8] Empaquetando Lambda Layer (pg8000)..."

LAYER_DIR="/tmp/b612-layer"
rm -rf "$LAYER_DIR" && mkdir -p "$LAYER_DIR/python"

pip install pg8000 scramp -t "$LAYER_DIR/python/" -q \
  --platform manylinux2014_x86_64 \
  --only-binary=:all: \
  --python-version 3.12 \
  --implementation cp

cd "$LAYER_DIR" && zip -r layer.zip python/ -q

aws lambda publish-layer-version \
  --layer-name "${PROJECT}-pg8000" \
  --description "pg8000 pure-Python PostgreSQL driver para B612" \
  --zip-file fileb:///tmp/b612-layer/layer.zip \
  --compatible-runtimes python3.12 \
  --compatible-architectures x86_64 \
  --region "$REGION"

LAYER_ARN=$(aws lambda list-layer-versions \
  --layer-name "${PROJECT}-pg8000" \
  --query 'LayerVersions[0].LayerVersionArn' \
  --output text --region "$REGION")

echo "  ✓ Layer ARN: $LAYER_ARN"

# ─── 5. LAMBDA FUNCTION ──────────────────────────────────────
echo ""
echo "[5/8] Desplegando Lambda extract..."

zip -j /tmp/b612-extract.zip "$SCRIPT_DIR/lambda/extract.py" -q

aws lambda create-function \
  --function-name "$LAMBDA_FUNCTION" \
  --runtime python3.12 \
  --role "$LAMBDA_ROLE_ARN" \
  --handler extract.lambda_handler \
  --zip-file fileb:///tmp/b612-extract.zip \
  --timeout 300 \
  --memory-size 512 \
  --layers "$LAYER_ARN" \
  --environment "Variables={
    S3_BUCKET=${BUCKET_NAME},
    SECRET_NAME=${SECRET_NAME},
    AWS_REGION_NAME=${REGION}
  }" \
  --description "B612 — extrae tablas OLTP a S3 raw/ con idempotencia" \
  --region "$REGION"

echo "  ✓ Lambda: $LAMBDA_FUNCTION"

# ─── 6. GLUE SCRIPT → S3 ─────────────────────────────────────
echo ""
echo "[6/8] Subiendo script Glue PySpark..."

aws s3 cp "$SCRIPT_DIR/glue/transform_kpis.py" \
  "s3://${BUCKET_NAME}/scripts/transform_kpis.py"

echo "  ✓ s3://${BUCKET_NAME}/scripts/transform_kpis.py"

# ─── 7. GLUE JOB ─────────────────────────────────────────────
echo ""
echo "[7/8] Creando Glue Job..."

aws glue create-job \
  --name "$GLUE_JOB" \
  --role "$GLUE_ROLE_ARN" \
  --command "{
    \"Name\": \"glueetl\",
    \"ScriptLocation\": \"s3://${BUCKET_NAME}/scripts/transform_kpis.py\",
    \"PythonVersion\": \"3\"
  }" \
  --default-arguments "{
    \"--job-language\":          \"python\",
    \"--job-bookmark-option\":   \"job-bookmark-disable\",
    \"--S3_BUCKET\":             \"${BUCKET_NAME}\",
    \"--enable-metrics\":        \"\",
    \"--enable-spark-ui\":       \"true\",
    \"--spark-event-logs-path\": \"s3://${BUCKET_NAME}/spark-logs/\",
    \"--TempDir\":               \"s3://${BUCKET_NAME}/tmp/\"
  }" \
  --glue-version "4.0" \
  --number-of-workers 2 \
  --worker-type G.1X \
  --timeout 60 \
  --description "B612 — transforma raw CSV a KPIs Parquet en curated/" \
  --region "$REGION"

echo "  ✓ Glue Job: $GLUE_JOB (Glue 4.0, Spark, 2×G.1X)"

# ─── 8. STEP FUNCTIONS STATE MACHINE ─────────────────────────
echo ""
echo "[8/8] Creando Step Functions state machine..."

LAMBDA_ARN="arn:aws:lambda:${REGION}:${ACCOUNT_ID}:function:${LAMBDA_FUNCTION}"

cat > /tmp/b612-sfn-definition.json << SFNDEF
{
  "Comment": "B612 ETL Pipeline diario: Extract → S3 raw → Glue → S3 curated (KPIs)",
  "StartAt": "ExtractRawData",
  "States": {

    "ExtractRawData": {
      "Type": "Task",
      "Resource": "arn:aws:states:::lambda:invoke",
      "Parameters": {
        "FunctionName": "${LAMBDA_ARN}",
        "Payload": {
          "execution_date.\$": "\$\$.Execution.StartTime"
        }
      },
      "ResultPath": "$.extract_result",
      "Retry": [{
        "ErrorEquals": [
          "Lambda.ServiceException",
          "Lambda.AWSLambdaException",
          "Lambda.SdkClientException"
        ],
        "IntervalSeconds": 30,
        "MaxAttempts": 2,
        "BackoffRate": 2.0
      }],
      "Catch": [{
        "ErrorEquals": ["States.ALL"],
        "ResultPath": "$.error",
        "Next": "ExtractFailed"
      }],
      "Next": "CheckIdempotency"
    },

    "CheckIdempotency": {
      "Type": "Choice",
      "Comment": "Si la extracción ya corrió hoy, saltar transform",
      "Choices": [{
        "Variable": "$.extract_result.Payload.status",
        "StringEquals": "skipped",
        "Next": "AlreadyProcessedToday"
      }],
      "Default": "TransformKPIs"
    },

    "AlreadyProcessedToday": {
      "Type": "Succeed",
      "Comment": "Idempotencia OK — el pipeline ya corrió hoy"
    },

    "TransformKPIs": {
      "Type": "Task",
      "Resource": "arn:aws:states:::glue:startJobRun.sync",
      "Parameters": {
        "JobName": "${GLUE_JOB}",
        "Arguments": {
          "--execution_date.\$": "$.extract_result.Payload.execution_date",
          "--S3_BUCKET": "${BUCKET_NAME}"
        }
      },
      "ResultPath": "$.glue_result",
      "Retry": [{
        "ErrorEquals": ["States.ALL"],
        "IntervalSeconds": 60,
        "MaxAttempts": 1
      }],
      "Catch": [{
        "ErrorEquals": ["States.ALL"],
        "ResultPath": "$.error",
        "Next": "TransformFailed"
      }],
      "Next": "PipelineSuccess"
    },

    "PipelineSuccess": {
      "Type": "Succeed",
      "Comment": "KPIs disponibles en s3://${BUCKET_NAME}/curated/kpis/"
    },

    "ExtractFailed": {
      "Type": "Fail",
      "Error": "ExtractError",
      "Cause": "Lambda de extracción falló — ver CloudWatch Logs"
    },

    "TransformFailed": {
      "Type": "Fail",
      "Error": "TransformError",
      "Cause": "Glue Job falló — ver Spark UI logs"
    }
  }
}
SFNDEF

aws stepfunctions create-state-machine \
  --name "$SFN_NAME" \
  --definition file:///tmp/b612-sfn-definition.json \
  --role-arn "$SFN_ROLE_ARN" \
  --type STANDARD \
  --region "$REGION"

SFN_ARN="arn:aws:states:${REGION}:${ACCOUNT_ID}:stateMachine:${SFN_NAME}"
echo "  ✓ State Machine: $SFN_ARN"

# ─── 9. EVENTBRIDGE SCHEDULER (12:00 UTC diario) ─────────────
echo ""
echo "[9/9] Creando EventBridge Scheduler (cron 12:00 UTC)..."

aws scheduler create-schedule \
  --name "${PROJECT}-daily-etl" \
  --description "Dispara el pipeline ETL de B612 todos los días a las 12:00 UTC" \
  --schedule-expression "cron(0 12 * * ? *)" \
  --schedule-expression-timezone "UTC" \
  --flexible-time-window '{"Mode": "OFF"}' \
  --target "{
    \"Arn\":     \"${SFN_ARN}\",
    \"RoleArn\": \"${SCHEDULER_ROLE_ARN}\",
    \"Input\":   \"{}\"
  }" \
  --state ENABLED \
  --region "$REGION"

echo "  ✓ Scheduler: diario 12:00 UTC → $SFN_NAME"

# ─── RESUMEN ─────────────────────────────────────────────────
echo ""
echo "======================================================"
echo " DEPLOY COMPLETADO"
echo "======================================================"
echo " Bucket        : s3://$BUCKET_NAME"
echo "   raw/        → CSV por tabla, particionado year/month/day"
echo "   curated/    → KPIs Parquet listos para consumo"
echo " Lambda        : $LAMBDA_FUNCTION"
echo " Glue Job      : $GLUE_JOB"
echo " State Machine : $SFN_NAME"
echo " Scheduler     : diario 12:00 UTC"
echo ""
echo " ── Ejecución manual (test) ──────────────────────────"
echo " aws stepfunctions start-execution \\"
echo "   --state-machine-arn $SFN_ARN \\"
echo "   --name \"manual-\$(date +%Y%m%d%H%M%S)\" \\"
echo "   --region $REGION"
echo ""
echo " ── KPIs output ──────────────────────────────────────"
echo " aws s3 ls s3://${BUCKET_NAME}/curated/kpis/ --recursive"
echo "======================================================"
