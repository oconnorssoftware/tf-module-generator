#!/usr/bin/env python3
"""
Terraform Module Generator
Generate production-ready Terraform modules automatically
"""

import argparse
import os
import json
from datetime import datetime
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()

class TerraformModuleGenerator:
    def __init__(self, service, environment, name=None):
        self.service = service.lower()
        self.environment = environment.lower()
        self.name = name or f"{service}-{environment}"
        self.timestamp = datetime.now().isoformat()

        self.module_templates = {
            's3': self._generate_s3_module,
            'ec2': self._generate_ec2_module,
            'rds': self._generate_rds_module,
            'lambda': self._generate_lambda_module,
            'vpc': self._generate_vpc_module,
        }

    def generate(self):
        """Generate the complete module"""
        if self.service not in self.module_templates:
            console.print(f"[red]❌ Service '{self.service}' not supported. Supported: {', '.join(self.module_templates.keys())}[/red]")
            return False

        console.print(Panel.fit(f"[bold cyan]Generating {self.service.upper()} module for {self.environment}[/bold cyan]", padding=(1, 2)))

        module_dir = Path(f"modules/{self.name}")
        module_dir.mkdir(parents=True, exist_ok=True)

        # Generate module files
        self.module_templates[self.service](module_dir)
        self._generate_variables(module_dir)
        self._generate_outputs(module_dir)
        self._generate_readme(module_dir)
        self._generate_examples(module_dir)

        console.print(f"\n[green]✅ Module generated successfully: {module_dir}/[/green]")
        return True

    def _generate_s3_module(self, module_dir):
        """Generate S3 bucket module"""
        main_tf = module_dir / "main.tf"
        main_tf.write_text(f"""# S3 Bucket Module - Auto-generated {self.timestamp}
# Environment: {self.environment}

resource "aws_s3_bucket" "this" {{
  bucket = var.bucket_name
  tags    = var.tags
}}

resource "aws_s3_bucket_ownership_controls" "this" {{
  bucket = aws_s3_bucket.this.id

  rule {{
    object_ownership = var.object_ownership
  }}
}}

resource "aws_s3_bucket_acl" "this" {{
  depends_on = [aws_s3_bucket_ownership_controls.this]

  bucket = aws_s3_bucket.this.id
  acl    = var.acl
}}

resource "aws_s3_bucket_versioning" "this" {{
  bucket = aws_s3_bucket.this.id

  versioning_configuration {{
    status = var.versioning_enabled ? "Enabled" : "Suspended"
  }}
}}

resource "aws_s3_bucket_server_side_encryption_configuration" "this" {{
  bucket = aws_s3_bucket.this.id

  rule {{
    apply_server_side_encryption_by_default {{
      sse_algorithm = var.sse_algorithm
    }}
  }}
}}

resource "aws_s3_bucket_logging" "this" {{
  count = var.enable_logging ? 1 : 0

  bucket = aws_s3_bucket.this.id

  target_bucket = var.logging_target_bucket
  target_prefix = var.logging_prefix
}}

resource "aws_s3_bucket_public_access_block" "this" {{
  bucket = aws_s3_bucket.this.id

  block_public_acls       = var.block_public_acls
  block_public_policy     = var.block_public_policy
  ignore_public_acls      = var.ignore_public_acls
  restrict_public_buckets = var.restrict_public_buckets
}}

resource "aws_s3_bucket_policy" "this" {{
  count = var.policy != null ? 1 : 0

  bucket = aws_s3_bucket.this.id
  policy = var.policy
}}

resource "aws_s3_bucket_lifecycle_configuration" "this" {{
  count = var.enable_lifecycle ? 1 : 0

  bucket = aws_s3_bucket.this.id

  rule {{
    id     = "default-lifecycle"
    status = var.lifecycle_enabled ? "Enabled" : "Disabled"

    noncurrent_version_expiration {{
      noncurrent_days = var.noncurrent_version_expiration_days
    }}

    abort_incomplete_multipart_upload {{
      days_after_initiation = var.abort_incomplete_multipart_upload_days
    }}
  }}
}}
""")

    def _generate_ec2_module(self, module_dir):
        """Generate EC2 instance module"""
        main_tf = module_dir / "main.tf"
        main_tf.write_text(f"""# EC2 Instance Module - Auto-generated {self.timestamp}
# Environment: {self.environment}

resource "aws_instance" "this" {{
  count         = var.instance_count
  ami           = var.ami_id
  instance_type = var.instance_type

  subnet_id                   = var.subnet_id
  vpc_security_group_ids      = var.security_group_ids
  associate_public_ip_address = var.associate_public_ip_address
  iam_instance_profile        = var.iam_instance_profile

  user_data = var.user_data != null ? base64encode(var.user_data) : null

  monitoring    = var.enable_detailed_monitoring
  get_password_data = var.get_password_data

  tags = merge(
    {{
      Name        = format("%s-%s", var.name, count.index + 1)
      Environment = var.environment
    }},
    var.tags
  )

  volume_tags = var.volume_tags
}}

resource "aws_ebs_volume" "this" {{
  count = var.enable_ebs_volume ? var.instance_count : 0

  availability_zone = aws_instance.this[count.index].availability_zone
  size              = var.ebs_volume_size
  type              = var.ebs_volume_type
  encrypted         = var.ebs_encrypted
  kms_key_id        = var.ebs_kms_key_id

  tags = merge(
    {{
      Name        = format("%s-ebs-%s", var.name, count.index + 1)
      Environment = var.environment
    }},
    var.tags
  )
}}

resource "aws_volume_attachment" "this" {{
  count = var.enable_ebs_volume ? var.instance_count : 0

  device_name = var.ebs_device_name
  volume_id   = aws_ebs_volume.this[count.index].id
  instance_id = aws_instance.this[count.index].id
}}

data "aws_ami" "latest" {{
  count = var.ami_id == null ? 1 : 0

  most_recent = true
  owners      = var.ami_owners

  filter {{
    name   = "name"
    values = [var.ami_filter]
  }}

  filter {{
    name   = "virtualization-type"
    values = ["hvm"]
  }}
}}
""")

    def _generate_rds_module(self, module_dir):
        """Generate RDS database module"""
        main_tf = module_dir / "main.tf"
        main_tf.write_text(f"""# RDS Database Module - Auto-generated {self.timestamp}
# Environment: {self.environment}

resource "aws_db_instance" "this" {{
  identifier = var.identifier

  engine         = var.engine
  engine_version = var.engine_version
  instance_class = var.instance_class

  allocated_storage     = var.allocated_storage
  storage_type          = var.storage_type
  storage_encrypted     = var.storage_encrypted
  kms_key_id            = var.kms_key_id
  max_allocated_storage = var.max_allocated_storage

  db_name  = var.db_name
  username = var.username
  password = var.password

  multi_az               = var.multi_az
  db_subnet_group_name   = aws_db_subnet_group.this.name
  vpc_security_group_ids = var.security_group_ids

  backup_retention_period = var.backup_retention_period
  backup_window           = var.backup_window

  maintenance_window              = var.maintenance_window
  auto_minor_version_upgrade      = var.auto_minor_version_upgrade
  allow_major_version_upgrade     = var.allow_major_version_upgrade
  apply_immediately               = var.apply_immediately
  skip_final_snapshot             = var.skip_final_snapshot
  final_snapshot_identifier       = var.final_snapshot_identifier
  copy_tags_to_snapshot           = var.copy_tags_to_snapshot
  delete_automated_backups        = var.delete_automated_backups

  monitoring_interval = var.monitoring_interval
  monitoring_role_arn = var.monitoring_role_arn

  performance_insights_enabled      = var.performance_insights_enabled
  performance_insights_retention_period = var.performance_insights_retention_period

  deletion_protection = var.deletion_protection

  tags = merge(
    {{
      Name        = var.name
      Environment = var.environment
    }},
    var.tags
  )
}}

resource "aws_db_subnet_group" "this" {{
  name       = "${{var.identifier}}-subnet-group"
  subnet_ids = var.subnet_ids

  tags = merge(
    {{
      Name        = "${{var.identifier}}-subnet-group"
      Environment = var.environment
    }},
    var.tags
  )
}}

resource "aws_cloudwatch_metric_alarm" "cpu" {{
  count = var.create_alarms ? 1 : 0

  alarm_name          = "${{var.identifier}}-cpu-high"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "CPUUtilization"
  namespace           = "AWS/RDS"
  period              = "300"
  statistic           = "Average"
  threshold           = var.cpu_alarm_threshold

  alarm_description = "This metric monitors EC2 CPU utilization"
  alarm_actions     = var.alarm_actions

  dimensions {{
    DBInstanceIdentifier = aws_db_instance.this.identifier
  }}
}}
""")

    def _generate_lambda_module(self, module_dir):
        """Generate Lambda function module"""
        main_tf = module_dir / "main.tf"
        main_tf.write_text(f"""# Lambda Function Module - Auto-generated {self.timestamp}
# Environment: {self.environment}

resource "aws_lambda_function" "this" {{
  filename      = var.source_file
  function_name = var.function_name
  role          = aws_iam_role.lambda.arn
  handler       = var.handler

  source_code_hash = filebase64sha256(var.source_file)

  runtime = var.runtime
  timeout = var.timeout
  memory_size = var.memory_size

  environment {{
    variables = var.environment_variables
  }}

  vpc_config {{
    subnet_ids         = var.subnet_ids
    security_group_ids = var.security_group_ids
  }}

  tags = merge(
    {{
      Name        = var.function_name
      Environment = var.environment
    }},
    var.tags
  )
}}

resource "aws_iam_role" "lambda" {{
  name = "${{var.function_name}}-lambda-role"

  assume_role_policy = jsonencode({{
    Version = "2012-10-17"
    Statement = [
      {{
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {{
          Service = "lambda.amazonaws.com"
        }}
      }}
    ]
  }})

  tags = var.tags
}}

resource "aws_iam_role_policy_attachment" "basic" {{
  role       = aws_iam_role.lambda.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}}

resource "aws_lambda_permission" "api_gateway" {{
  count = var.enable_api_gateway ? 1 : 0

  statement_id  = "AllowExecutionFromAPIGateway"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.this.arn
  principal     = "apigateway.amazonaws.com"
}}

resource "aws_cloudwatch_log_group" "this" {{
  name              = "/aws/lambda/${{var.function_name}}"
  retention_in_days = var.log_retention_days
}}
""")

    def _generate_vpc_module(self, module_dir):
        """Generate VPC module"""
        main_tf = module_dir / "main.tf"
        main_tf.write_text(f"""# VPC Module - Auto-generated {self.timestamp}
# Environment: {self.environment}

resource "aws_vpc" "this" {{
  cidr_block           = var.vpc_cidr
  enable_dns_hostnames = var.enable_dns_hostnames
  enable_dns_support   = var.enable_dns_support

  tags = merge(
    {{
      Name        = var.name
      Environment = var.environment
    }},
    var.tags
  )
}}

resource "aws_internet_gateway" "this" {{
  count = var.enable_internet_gateway ? 1 : 0

  vpc_id = aws_vpc.this.id

  tags = merge(
    {{
      Name        = "${{var.name}}-igw"
      Environment = var.environment
    }},
    var.tags
  )
}}

resource "aws_subnet" "public" {{
  count = var.public_subnet_count

  vpc_id                  = aws_vpc.this.id
  cidr_block              = cidrsubnet(var.vpc_cidr, 8, count.index)
  availability_zone       = var.availability_zones[count.index % length(var.availability_zones)]
  map_public_ip_on_launch = true

  tags = merge(
    {{
      Name        = format("%s-public-%s", var.name, count.index)
      Environment = var.environment
      Type        = "Public"
    }},
    var.tags
  )
}}

resource "aws_subnet" "private" {{
  count = var.private_subnet_count

  vpc_id            = aws_vpc.this.id
  cidr_block        = cidrsubnet(var.vpc_cidr, 8, var.public_subnet_count + count.index)
  availability_zone = var.availability_zones[count.index % length(var.availability_zones)]

  tags = merge(
    {{
      Name        = format("%s-private-%s", var.name, count.index)
      Environment = var.environment
      Type        = "Private"
    }},
    var.tags
  )
}}

resource "aws_nat_gateway" "this" {{
  count = var.enable_nat_gateway ? var.nat_gateway_count : 0

  allocation_id = aws_eip.nat[count.index].id
  subnet_id     = aws_subnet.public[count.index].id

  tags = merge(
    {{
      Name        = format("%s-nat-%s", var.name, count.index)
      Environment = var.environment
    }},
    var.tags
  )

  depends_on = [aws_internet_gateway.this[0]]
}}

resource "aws_eip" "nat" {{
  count = var.enable_nat_gateway ? var.nat_gateway_count : 0

  domain = "vpc"

  tags = merge(
    {{
      Name        = format("%s-eip-nat-%s", var.name, count.index)
      Environment = var.environment
    }},
    var.tags
  )
}}

resource "aws_route_table" "public" {{
  vpc_id = aws_vpc.this.id

  route {{
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.this[0].id
  }}

  tags = merge(
    {{
      Name        = format("%s-public-rt", var.name)
      Environment = var.environment
    }},
    var.tags
  )
}}

resource "aws_route_table" "private" {{
  count = var.enable_nat_gateway ? var.nat_gateway_count : 0

  vpc_id = aws_vpc.this.id

  route {{
    cidr_block     = "0.0.0.0/0"
    nat_gateway_id = aws_nat_gateway.this[count.index].id
  }}

  tags = merge(
    {{
      Name        = format("%s-private-rt-%s", var.name, count.index)
      Environment = var.environment
    }},
    var.tags
  )
}}

resource "aws_route_table_association" "public" {{
  count = var.public_subnet_count

  subnet_id      = aws_subnet.public[count.index].id
  route_table_id = aws_route_table.public.id
}}

resource "aws_route_table_association" "private" {{
  count = var.private_subnet_count

  subnet_id      = aws_subnet.private[count.index].id
  route_table_id = var.enable_nat_gateway ? aws_route_table.private[count.index % var.nat_gateway_count].id : aws_route_table.public.id
}}
""")

    def _generate_variables(self, module_dir):
        """Generate variables.tf"""
        variables_tf = module_dir / "variables.tf"

        # Different variables based on service
        if self.service == 's3':
            variables = '''
variable "bucket_name" {
  description = "Name of the S3 bucket"
  type        = string
}

variable "tags" {
  description = "Tags to apply to resources"
  type        = map(string)
  default     = {}
}

variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "versioning_enabled" {
  description = "Enable versioning on the bucket"
  type        = bool
  default     = true
}

variable "sse_algorithm" {
  description = "Server-side encryption algorithm"
  type        = string
  default     = "AES256"
}

variable "acl" {
  description = "Canned ACL to apply"
  type        = string
  default     = "private"
}

variable "object_ownership" {
  description = "Object ownership setting"
  type        = string
  default     = "BucketOwnerPreferred"
}

variable "enable_logging" {
  description = "Enable S3 access logging"
  type        = bool
  default     = false
}

variable "logging_target_bucket" {
  description = "Target bucket for access logs"
  type        = string
  default     = ""
}

variable "logging_prefix" {
  description = "Prefix for log objects"
  type        = string
  default     = "logs/"
}

variable "block_public_acls" {
  description = "Block public ACLs"
  type        = bool
  default     = true
}

variable "block_public_policy" {
  description = "Block public policy"
  type        = bool
  default     = true
}

variable "ignore_public_acls" {
  description = "Ignore public ACLs"
  type        = bool
  default     = true
}

variable "restrict_public_buckets" {
  description = "Restrict public buckets"
  type        = bool
  default     = true
}

variable "policy" {
  description = "Bucket policy as JSON"
  type        = string
  default     = null
}

variable "enable_lifecycle" {
  description = "Enable lifecycle configuration"
  type        = bool
  default     = true
}

variable "lifecycle_enabled" {
  description = "Enable lifecycle rules"
  type        = bool
  default     = true
}

variable "noncurrent_version_expiration_days" {
  description = "Days until non-current versions expire"
  type        = number
  default     = 90
}

variable "abort_incomplete_multipart_upload_days" {
  description = "Days to abort incomplete multipart uploads"
  type        = number
  default     = 7
}
'''
        elif self.service == 'ec2':
            variables = '''
variable "name" {
  description = "Name of the instance"
  type        = string
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "dev"
}

variable "instance_count" {
  description = "Number of instances to create"
  type        = number
  default     = 1
}

variable "ami_id" {
  description = "AMI ID to use"
  type        = string
  default     = null
}

variable "ami_owners" {
  description = "AMI owners to filter"
  type        = list(string)
  default     = ["amazon", "aws-marketplace"]
}

variable "ami_filter" {
  description = "AMI filter pattern"
  type        = string
  default     = "amzn2-ami-hvm-*"
}

variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  default     = "t3.micro"
}

variable "subnet_id" {
  description = "Subnet ID for the instance"
  type        = string
}

variable "security_group_ids" {
  description = "Security group IDs"
  type        = list(string)
  default     = []
}

variable "associate_public_ip_address" {
  description = "Associate public IP address"
  type        = bool
  default     = false
}

variable "iam_instance_profile" {
  description = "IAM instance profile name"
  type        = string
  default     = null
}

variable "user_data" {
  description = "User data script"
  type        = string
  default     = null
}

variable "enable_detailed_monitoring" {
  description = "Enable detailed monitoring"
  type        = bool
  default     = false
}

variable "get_password_data" {
  description = "Get password data for Windows instances"
  type        = bool
  default     = false
}

variable "tags" {
  description = "Tags to apply"
  type        = map(string)
  default     = {}
}

variable "volume_tags" {
  description = "Tags for EBS volumes"
  type        = map(string)
  default     = {}
}

variable "enable_ebs_volume" {
  description = "Attach additional EBS volume"
  type        = bool
  default     = false
}

variable "ebs_volume_size" {
  description = "EBS volume size in GB"
  type        = number
  default     = 100
}

variable "ebs_volume_type" {
  description = "EBS volume type"
  type        = string
  default     = "gp3"
}

variable "ebs_encrypted" {
  description = "Encrypt EBS volume"
  type        = bool
  default     = true
}

variable "ebs_kms_key_id" {
  description = "KMS key ID for EBS encryption"
  type        = string
  default     = null
}

variable "ebs_device_name" {
  description = "Device name for EBS attachment"
  type        = string
  default     = "/dev/sdh"
}
'''
        else:
            variables = '''
variable "tags" {
  description = "Tags to apply to resources"
  type        = map(string)
  default     = {}
}

variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
  default     = "dev"
}
'''

        variables_tf.write_text(variables)

    def _generate_outputs(self, module_dir):
        """Generate outputs.tf"""
        outputs_tf = module_dir / "outputs.tf"

        # Different outputs based on service
        if self.service == 's3':
            outputs = '''
output "bucket_id" {
  description = "ID of the S3 bucket"
  value       = aws_s3_bucket.this.id
}

output "bucket_arn" {
  description = "ARN of the S3 bucket"
  value       = aws_s3_bucket.this.arn
}

output "bucket_domain_name" {
  description = "Domain name of the bucket"
  value       = aws_s3_bucket.this.bucket_domain_name
}

output "bucket_region" {
  description = "AWS region of the bucket"
  value       = aws_s3_bucket.this.region
}
'''
        elif self.service == 'ec2':
            outputs = '''
output "instance_ids" {
  description = "IDs of the EC2 instances"
  value       = aws_instance.this[*].id
}

output "public_ips" {
  description = "Public IP addresses"
  value       = aws_instance.this[*].public_ip
}

output "private_ips" {
  description = "Private IP addresses"
  value       = aws_instance.this[*].private_ip
}

output "instance_type" {
  description = "Instance type"
  value       = var.instance_type
}
'''
        else:
            outputs = '''
output "module_output" {
  description = "Module output"
  value       = "Generated module"
}
'''

        outputs_tf.write_text(outputs)

    def _generate_readme(self, module_dir):
        """Generate README.md for the module"""
        readme = module_dir / "README.md"
        readme.write_text(f"""# {self.service.upper()} Module

Auto-generated Terraform module for {self.service.upper()} on AWS.

## Usage

```hcl
module "{self.name}" {{
  source = "./modules/{self.name}"

  # Required variables
  tags = {{
    Project     = "MyProject"
    Environment = "{self.environment}"
  }}
}}
```

## Requirements

- Terraform >= 1.0
- AWS Provider >= 4.0

## Inputs

See `variables.tf` for all available inputs.

## Outputs

See `outputs.tf` for all available outputs.

## Generated

Generated by Terraform Module Generator on {self.timestamp}
""")

    def _generate_examples(self, module_dir):
        """Generate example usage"""
        examples_dir = module_dir / "examples"
        examples_dir.mkdir(exist_ok=True)

        example_tf = examples_dir / "main.tf"
        example_tf.write_text(f"""# Example usage of {self.service} module

module "{self.name}" {{
  source = "../"

  tags = {{
    Project     = "ExampleProject"
    Environment = "{self.environment}"
    ManagedBy   = "Terraform"
  }}
}}

# Additional resources can be added here
""")

        example_outputs = examples_dir / "outputs.tf"
        example_outputs.write_text(f'''output "{self.name}_id" {{
  description = "{self.service} resource ID"
  value       = module.{self.name}.bucket_id
}}
''')


def main():
    parser = argparse.ArgumentParser(description='Generate Terraform modules')
    parser.add_argument('--service', required=True, choices=['s3', 'ec2', 'rds', 'lambda', 'vpc'],
                        help='AWS service to generate module for')
    parser.add_argument('--env', required=True, help='Environment (dev, staging, prod)')
    parser.add_argument('--name', help='Module name')
    args = parser.parse_args()

    generator = TerraformModuleGenerator(
        service=args.service,
        environment=args.env,
        name=args.name
    )

    success = generator.generate()

    if not success:
        exit(1)


if __name__ == '__main__':
    main()