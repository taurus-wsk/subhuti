# 第一阶段：使用 Golang 官方镜像构建应用
FROM golang:latest as builder

WORKDIR /app

COPY . .
RUN GOOS=linux GOARCH=amd64 go build -ldflags "-s -w" -o go ./main/main.go
# 第二阶段：使用 Ubuntu 作为运行时环境
FROM ubuntu:latest

# 安装必要的依赖（仅运行应用所需的最小依赖）
# RUN apt-get update && apt-get install -y \
#     ca-certificates \
#     && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY --from=builder /app/eckert .

EXPOSE 8001
CMD ["./eckert", "-name", "release"]
# CMD ["./go"]
 
# docker build -t swr.cn-north-4.myhuaweicloud.com/orion/go:0.1 .
  
# docker push swr.cn-north-4.myhuaweicloud.com/orion/go:0.1
# ctr image push --user cn-north-4@HST3W8BWGVPD3Q3MM4I3:1ec2d28d5a467ca5d650d322617e40af8ab9836c88a8c6d31147f2170127f33b swr.cn-north-4.myhuaweicloud.com/orion/go:0.2