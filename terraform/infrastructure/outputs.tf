output "vpc_id" {
  value = aws_vpc.greengrid.id
}

output "public_subnet_id" {
  value = aws_subnet.public.id
}

output "security_group_id" {
  value = aws_security_group.portal.id
}

output "ec2_instance_id" {
  value = aws_instance.portal.id
}

output "public_ip" {
  value = aws_instance.portal.public_ip
}

output "public_dns" {
  value = aws_instance.portal.public_dns
}

