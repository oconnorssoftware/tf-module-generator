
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
