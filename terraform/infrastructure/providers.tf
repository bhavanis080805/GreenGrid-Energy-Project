provider "aws" {
  region  = var.aws_region
  profile = var.aws_profile

  default_tags {
    tags = {
      Project     = var.project_name
      Team        = var.team_name
      Environment = var.environment
    }
  }
}
