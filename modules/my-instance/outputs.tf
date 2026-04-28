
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
