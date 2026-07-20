data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"] # Canonical

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd/ubuntu-jammy-22.04-amd64-server-*"]
  }
}

resource "aws_launch_template" "app" {
  name_prefix   = "${var.project_name}-lt-"
  image_id      = data.aws_ami.ubuntu.id
  instance_type = var.instance_type
  key_name      = var.key_name

  vpc_security_group_ids = [var.app_sg_id]

  user_data = base64encode(templatefile("${path.module}/user_data.sh.tpl", {
    repo_url        = var.repo_url
    repo_branch     = var.repo_branch
    db_endpoint     = var.db_endpoint
    db_name         = var.db_name
    db_username     = var.db_username
    db_password     = var.db_password
    storage_type    = var.storage_type
    azure_conn_str  = var.azure_conn_str
    azure_container = var.azure_container
    openweather_key = var.openweather_key
    secret_key      = var.secret_key
    app_port        = var.app_port
  }))

  tag_specifications {
    resource_type = "instance"
    tags = {
      Name = "${var.project_name}-app"
    }
  }
}

resource "aws_autoscaling_group" "app" {
  name                = "${var.project_name}-asg"
  desired_capacity    = var.desired_capacity
  min_size            = var.min_size
  max_size            = var.max_size
  vpc_zone_identifier = var.subnet_ids
  target_group_arns   = [var.target_group_arn]

  health_check_type         = "ELB"
  health_check_grace_period = 480

  launch_template {
    id      = aws_launch_template.app.id
    version = "$Latest"
  }

  # Distribuye las instancias entre todas las AZ disponibles en subnet_ids
  tag {
    key                 = "Name"
    value               = "${var.project_name}-app"
    propagate_at_launch = true
  }

  instance_refresh {
    strategy = "Rolling"
    preferences {
      min_healthy_percentage = 50
    }
  }
}
