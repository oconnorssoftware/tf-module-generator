# Terraform Module Generator

**Generate production-ready Terraform modules in seconds, not hours.**

## What It Does

- Creates complete, best-practice Terraform modules for AWS services
- Includes tags, naming conventions, security groups, and IAM roles
- Supports multiple environments (dev, staging, prod)
- Outputs documentation and examples
- Compatible with Terraform module registry standards

## Quick Start

```bash
pip install -r requirements.txt
python generate.py --service s3 --env prod
```

## Supported Services

- [x] S3 buckets (with encryption, versioning, logging)
- [x] EC2 instances (with security groups, IAM, user data)
- [x] RDS databases (with multi-AZ, backups, monitoring)
- [x] Lambda functions (with IAM, event triggers)
- [x] VPC (with subnets, route tables, NAT gateways)
- [ ] EKS clusters
- [ ] ECS services
- [ ] CloudFront distributions

## What You Get

For each module, you get:
- Complete Terraform module code
- `variables.tf` with all parameters
- `outputs.tf` with exported values
- `main.tf` with resource definitions
- `examples/` directory with usage examples
- `README.md` with documentation
- Compliance-ready (tags, security, logging)

## Example: S3 Module

```bash
python generate.py --service s3 --env prod --name my-bucket
```

Generates:
- Encrypted S3 bucket
- Versioning enabled
- Server-side access logging
- Bucket policy for security
- CloudWatch metrics
- Proper tagging
- Documentation and examples

## Use Cases

- **DevOps teams:** Standardize infrastructure across projects
- **Consultants:** Quickly spin up client environments
- **Startups:** Ship infrastructure fast without mistakes
- **Enterprises:** Enforce company standards automatically

## License

MIT - Use freely, modify as needed

**GitHub:** https://github.com/oconnorssoftware/tf-module-generator

---

**Built by:** O'Connor's Software