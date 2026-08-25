terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  backend "s3" {
    bucket         = "payos-terraform-state"
    key            = "infrastructure/terraform.tfstate"
    region         = "us-east-1"
    dynamodb_table = "payos-terraform-locks"
    encrypt        = true
  }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "payos"
      Environment = var.environment
      ManagedBy   = "terraform"
    }
  }
}

# Variables
variable "aws_region" {
  description = "AWS region for resources"
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Deployment environment (development, staging, production)"
  type        = string
  default     = "development"
}

# Placeholder modules - to be implemented
# module "networking" {
#   source      = "./modules/networking"
#   environment = var.environment
# }

# module "database" {
#   source      = "./modules/database"
#   environment = var.environment
# }

# module "cache" {
#   source      = "./modules/cache"
#   environment = var.environment
# }

# module "compute" {
#   source      = "./modules/compute"
#   environment = var.environment
# }

# module "monitoring" {
#   source      = "./modules/monitoring"
#   environment = var.environment
# }

# Outputs
output "aws_region" {
  description = "AWS region"
  value       = var.aws_region
}

output "environment" {
  description = "Current environment"
  value       = var.environment
}
