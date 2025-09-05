role_doc=$(cat <<EOF
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "logs:CreateLogGroup",
                "logs:CreateLogStream",
                "logs:PutLogEvents"
            ],
            "Resource": [
                "arn:aws:logs:$aws_region:$aws_account_id:log-group:/aws/lambda/$aws_lambda_name:*"
            ]
        },
        {
            "Effect": "Allow",
            "Action": [
                "s3:DeleteObject",
                "s3:GetObject",
                "s3:PutObject"
            ],
            "Resource": "arn:aws:s3:::$s3_bucket_name/*"
        },
        {
            "Effect": "Allow",
            "Action": [
                "textract:AnalyzeExpense"
            ],
            "Resource": "*"
        }
    ]
}
EOF
)

policy_doc=$(cat <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "lambda.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
EOF
)

echo "$policy_doc" > ./output_files/lambda-policy.json
echo "$role_doc" > ./output_files/lambda-custom-roles.json