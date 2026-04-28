# EC2 Instance Module - Auto-generated 2026-04-27T11:49:53.877468
# Environment: staging

resource "aws_instance" "this" {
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
    {
      Name        = format("%s-%s", var.name, count.index + 1)
      Environment = var.environment
    },
    var.tags
  )

  volume_tags = var.volume_tags
}

resource "aws_ebs_volume" "this" {
  count = var.enable_ebs_volume ? var.instance_count : 0

  availability_zone = aws_instance.this[count.index].availability_zone
  size              = var.ebs_volume_size
  type              = var.ebs_volume_type
  encrypted         = var.ebs_encrypted
  kms_key_id        = var.ebs_kms_key_id

  tags = merge(
    {
      Name        = format("%s-ebs-%s", var.name, count.index + 1)
      Environment = var.environment
    },
    var.tags
  )
}

resource "aws_volume_attachment" "this" {
  count = var.enable_ebs_volume ? var.instance_count : 0

  device_name = var.ebs_device_name
  volume_id   = aws_ebs_volume.this[count.index].id
  instance_id = aws_instance.this[count.index].id
}

data "aws_ami" "latest" {
  count = var.ami_id == null ? 1 : 0

  most_recent = true
  owners      = var.ami_owners

  filter {
    name   = "name"
    values = [var.ami_filter]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}
