package util

import (
	"os"

	"gopkg.in/yaml.v3"
)

type Config struct {
	API string `yaml:"api"`
}

func YamlData() {
	yamlFile, err := os.ReadFile("/etc/config/config.yaml")
	if err != nil {
		// log.Fatalf("读取配置文件失败: %v", err)
	}

	// 解析 YAML

	var config Config
	if err := yaml.Unmarshal(yamlFile, &config); err != nil {
		// log.Fatalf("解析配置文件失败: %v", err)
	}
}
