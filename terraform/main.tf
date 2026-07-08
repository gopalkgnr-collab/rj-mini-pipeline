# TERRAFORM - Infrastructure as Code (READING-LEVEL example)
# This file DECLARES the AWS resources this project would need in
# production. You don't apply this in your 4 days - you READ it,
# because at Raymond James you'll read files exactly like this.
#
# The workflow if you did apply it:
#   terraform init      (download the AWS provider)
#   terraform plan      (SHOW what would be created - always read this)
#   terraform apply     (create it)
#   terraform destroy   (tear it all down)

terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = "ap-south-1"        # Mumbai
}

# The S3 landing bucket - what data/raw/ stands in for locally
resource "aws_s3_bucket" "landing" {
  bucket = "rj-mini-landing-CHANGE-TO-UNIQUE-NAME"

  tags = {
    Project = "rj-mini-pipeline"
    Owner   = "ram"            # tagging = senior habit, cost tracking
  }
}

# Block ALL public access - non-negotiable in finance
resource "aws_s3_bucket_public_access_block" "landing" {
  bucket                  = aws_s3_bucket.landing.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Server-side encryption - also non-negotiable in finance
resource "aws_s3_bucket_server_side_encryption_configuration" "landing" {
  bucket = aws_s3_bucket.landing.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

# The Glue catalog database our tables would register into
resource "aws_glue_catalog_database" "finance" {
  name = "rj_mini_finance"
}
