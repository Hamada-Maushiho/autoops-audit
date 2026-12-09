# Konfigurasi Infrastructure as Code (IaC) untuk AWS Cloud
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = "ap-southeast-1" # Region Singapore (terdekat dengan Indonesia)
}

# 1. NETWORKING: Mengambil VPC Default
data "aws_vpc" "default" {
  default = true
}

# 2. SECURITY: Firewall (Security Group) untuk Server Payment API
resource "aws_security_group" "autoops_sg" {
  name        = "alto-autoops-security-group"
  description = "Membatasi akses SSH dan mengekspos port aplikasi secara terkontrol"
  vpc_id      = data.aws_vpc.default.id

  # Hanya izinkan SSH dari IP internal/kantor (bukan 0.0.0.0/0)
  ingress {
    description = "Restricted SSH Access"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["10.0.0.0/8"]
  }

  # Izinkan trafik HTTP internal untuk service monitoring
  ingress {
    description = "Internal Health Check"
    from_port   = 8080
    to_port     = 8080
    protocol    = "tcp"
    cidr_blocks = ["10.0.0.0/8"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# 3. COMPUTE INSTANCE: Server Linux Ubuntu untuk Menjalankan Cluster Kubernetes
resource "aws_instance" "autoops_node" {
  ami                    = "ami-060e277c0d4cce553" # Ubuntu Server 24.04 LTS (ap-southeast-1)
  instance_type          = "t3.micro"
  vpc_security_group_ids = [aws_security_group.autoops_sg.id]

  tags = {
    Name        = "alto-autoops-k8s-node"
    Environment = "Staging"
    ManagedBy   = "IT-Automation"
  }
}
