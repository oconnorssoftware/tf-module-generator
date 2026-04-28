# Example usage of s3 module

module "my-bucket" {
  source = "../"

  tags = {
    Project     = "ExampleProject"
    Environment = "prod"
    ManagedBy   = "Terraform"
  }
}

# Additional resources can be added here
