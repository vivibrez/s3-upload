# S3 upload page

A static page that uploads several files straight from the browser to S3 with a
presigned POST. The page holds no credentials: everything it needs travels in
the link's `#fragment`, which browsers never send to GitHub.

## Make a link

```bash
./make-link.py BUCKET incoming/some-folder/ --hours 48
```

Send the printed link. The holder can upload any number of files under that
prefix until the link expires. Files with the same name overwrite each other.

## One-time bucket setup (CORS)

```bash
aws s3api put-bucket-cors --bucket BUCKET --cors-configuration '{
  "CORSRules": [{
    "AllowedOrigins": ["https://vivibrez.github.io"],
    "AllowedMethods": ["POST"],
    "AllowedHeaders": ["*"],
    "MaxAgeSeconds": 3000
  }]
}'
```

This replaces any existing CORS rules on the bucket; merge them by hand if it has some.

## Link format

`PAGE_URL#<base64url(JSON of boto3 generate_presigned_post output: {"url", "fields"})>`
