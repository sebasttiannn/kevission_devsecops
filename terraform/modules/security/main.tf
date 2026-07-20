# --- SG del Load Balancer: recibe trafico de Internet en 80/443 ---
resource "aws_security_group" "alb" {
  name        = "${var.project_name}-alb-sg"
  description = "Permite HTTP/HTTPS desde Internet hacia el ALB"
  vpc_id      = var.vpc_id

  ingress {
    description = "HTTP"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "HTTPS"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "${var.project_name}-alb-sg" }
}

# --- SG de las instancias EC2 (app): solo recibe trafico del ALB + SSH admin ---
resource "aws_security_group" "app" {
  name        = "${var.project_name}-app-sg"
  description = "Solo permite trafico desde el ALB (puerto app) y SSH desde IP admin"
  vpc_id      = var.vpc_id

  ingress {
    description     = "App port desde el ALB"
    from_port       = var.app_port
    to_port         = var.app_port
    protocol        = "tcp"
    security_groups = [aws_security_group.alb.id]
  }

  ingress {
    description = "SSH solo desde IP administrativa"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.admin_cidr]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "${var.project_name}-app-sg" }
}

# --- SG de la base de datos: solo acepta conexiones desde las EC2 de la app ---
resource "aws_security_group" "db" {
  name        = "${var.project_name}-db-sg"
  description = "Solo permite MySQL/Aurora desde las instancias de la app (subred privada, sin IP publica)"
  vpc_id      = var.vpc_id

  ingress {
    description     = "MySQL/Aurora desde la app"
    from_port       = 3306
    to_port         = 3306
    protocol        = "tcp"
    security_groups = [aws_security_group.app.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "${var.project_name}-db-sg" }
}
