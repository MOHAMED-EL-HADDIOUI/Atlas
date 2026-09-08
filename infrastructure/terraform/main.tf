variable "bucket" { default = "atlas-warehouse" }
resource "aws_s3_bucket" "w" { bucket = var.bucket }
output "bucket" { value = aws_s3_bucket.w.id }
