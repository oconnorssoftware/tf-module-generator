# Example usage of ec2 module

module "my-instance" {
  source = "../"

  tags = {
    Project     = "ExampleProject"
    Environment = "staging"
    ManagedBy   = "Terraform"
  }
}

# Additional resources can be added here
