package main

import (
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"text/template"
)

// 模板数据
type TemplateData struct {
	ProjectName string // 项目名
	Module      string // 你传入 全小写：order
	ModuleUpper string
}

func TestGen(t *testing.T) {
	projectName := "eckert"
	moduleName := "order"

	// 切换到根目录
	os.Chdir("..")

	data := TemplateData{
		ProjectName: projectName,
		Module:      moduleName,
	}
	data.ModuleUpper = strings.ToUpper(data.Module[:1]) + data.Module[1:]

	generateAllFiles(data)

	// fmt.Printf("✅ 生成成功！项目：%s | 模块：%s\n", data.ProjectName, data.Module)
	// fmt.Println("📁 生成路径：app/" + data.Module + "_service")
	// fmt.Println("📁 生成路径：domain/" + data.Module)
	// fmt.Println("📁 生成路径：infra/")
}

func generateAllFiles(data TemplateData) {
	// domain 层
	mkfile(fmt.Sprintf("domain/%s/%s.go", data.Module, data.Module), tplDomainInterface, data)
	mkfile(fmt.Sprintf("domain/%s/aggregate/%s.go", data.Module, data.Module), tplAggregate, data)
	mkfile(fmt.Sprintf("domain/%s/dto/%s.go", data.Module, data.Module), tplDTO, data)
	mkfile(fmt.Sprintf("domain/%s/service/%s.go", data.Module, data.Module), tplService, data)

	// app 层
	mkfile(fmt.Sprintf("app/%s_service/%s.go", data.Module, data.Module), tplAppService, data)

	// infra 层
	mkfile(fmt.Sprintf("infra/repo/%s.go", data.Module), tplRepo, data)
}

// ✅ 文件已存在则跳过，不覆盖！
func mkfile(filePath string, tpl string, data TemplateData) {
	// ======================================
	// 🔥 关键：文件已存在，直接跳过，不覆盖
	// ======================================
	if _, err := os.Stat(filePath); err == nil {
		fmt.Println("⚠️  已存在，跳过：", filePath)
		return
	}

	dir := filepath.Dir(filePath)
	_ = os.MkdirAll(dir, 0755)

	file, err := os.Create(filePath)
	if err != nil {
		fmt.Println("创建文件失败：", err)
		return
	}
	defer file.Close()

	template.Must(template.New("").Parse(tpl)).Execute(file, data)
	fmt.Println("✅ 生成：", filePath)
}

// ==================== 模板 ====================
const tplDomainInterface = `package {{.Module}}

import (
	"context"
	"{{.ProjectName}}/domain/{{.Module}}/dto"
)

type I{{.ModuleUpper}}Repo interface {
	{{.ModuleUpper}}Func(ctx context.Context, req *dto.{{.ModuleUpper}}Req) (*dto.{{.ModuleUpper}}Res, error)
}
`

const tplAggregate = `package aggregate

type {{.ModuleUpper}} struct{}
`

const tplDTO = `package dto

import "{{.ProjectName}}/infra/pkg/ehttp"

type {{.ModuleUpper}}Req struct {
	UserName string ` + "`json:\"user_name\"`" + `
	UserId   string ` + "`json:\"user_id\"`" + `
	*ehttp.Request
}

type {{.ModuleUpper}}Res struct {
	UserName string ` + "`json:\"user_name\"`" + `
	UserId   string ` + "`json:\"user_id\"`" + `
	*ehttp.Response
}
`

const tplService = `package service

type {{.ModuleUpper}} struct{}
`

const tplAppService = `package {{.Module}}_service

import (
	"context"
	"{{.ProjectName}}/domain/{{.Module}}"
	"{{.ProjectName}}/domain/{{.Module}}/dto"
	"{{.ProjectName}}/infra/repo"
	"{{.ProjectName}}/infra/pkg/di"
)

type {{.ModuleUpper}}App struct {
	repo  {{.Module}}.I{{.ModuleUpper}}Repo
	cache di.ICache
	*di.BaseComponentNode
}

var {{.ModuleUpper}}AppData *{{.ModuleUpper}}App

func (b {{.ModuleUpper}}App) Build(c *di.Container) any {
	r, err := di.GetComponent[{{.Module}}.I{{.ModuleUpper}}Repo](c, repo.{{.ModuleUpper}}RepoData.ComponentID())
	if err != nil {
		return nil
	}
	return &{{.ModuleUpper}}App{
		repo: r,
	}
}

func New{{.ModuleUpper}}App() *{{.ModuleUpper}}App {
	{{.ModuleUpper}}AppData = &{{.ModuleUpper}}App{
		BaseComponentNode: di.NewBaseComponentNode(di.NodeApplication),
	}
	return {{.ModuleUpper}}AppData
}

func (s *{{.ModuleUpper}}App) {{.ModuleUpper}}Func(ctx context.Context, req *dto.{{.ModuleUpper}}Req) (*dto.{{.ModuleUpper}}Res, error) {
	return nil, nil
}
`

const tplRepo = `package repo

import (
	"{{.ProjectName}}/infra/pkg/di"
	"gorm.io/gorm"
)

type {{.ModuleUpper}}Repo struct {
	Db *gorm.DB
	*di.BaseComponentNode
}

var {{.ModuleUpper}}RepoData *{{.ModuleUpper}}Repo

func (b {{.ModuleUpper}}Repo) Build(c *di.Container) any {
	db := c.DB().GetDB().(*gorm.DB)
	return &{{.ModuleUpper}}Repo{
		Db: db,
	}
}

func New{{.ModuleUpper}}Repo() *{{.ModuleUpper}}Repo {
	{{.ModuleUpper}}RepoData = &{{.ModuleUpper}}Repo{
		BaseComponentNode: di.NewBaseComponentNode(di.NodeInfrastructure),
	}
	return {{.ModuleUpper}}RepoData
}
`
