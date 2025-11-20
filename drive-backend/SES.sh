aws sesv2 send-email \
  --region us-east-2 \
  --from-email-address no-reply@minidriveproject.com \
  --destination '{
    "ToAddresses": ["notthekyles@gmail.com"]
  }' \
  --content '{
    "Simple": {
      "Subject": { "Data": "MiniDrive SES test", "Charset": "UTF-8" },
      "Body": {
        "Text": { "Data": "Hello from SES! If you see this, sending works.", "Charset": "UTF-8" }
      }
    }
  }'
