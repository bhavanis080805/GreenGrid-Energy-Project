variable "aws_region" {
  description = "AWS deployment region"
  type        = string
}

variable "aws_profile" {
  description = "AWS CLI authentication profile"
  type        = string
}

variable "project_name" {
  description = "Project name"
  type        = string
}

variable "team_name" {
  description = "Team name"
  type        = string
}

variable "environment" {
  description = "Deployment environment"
  type        = string
}

variable "vpc_cidr" {
  description = "VPC CIDR block"
  type        = string
}

variable "public_subnet_cidr" {
  description = "Public subnet CIDR block"
  type        = string
}

variable "availability_zone" {
  description = "AWS availability zone"
  type        = string
}

variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  default     = "t3.small"
}

variable "admin_cidr" {
  description = "Public IP allowed to connect through SSH"
  type        = string
  default     = ""
}

variable "ec2_key_name" {
  description = "Existing EC2 key pair name"
  type        = string
  default     = ""
}
