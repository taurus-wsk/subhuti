package demo_service

import (
	"context"
	"eckert/domain/demo"
	"eckert/domain/demo/dto"

	"eckert/infra/repo"

	"eckert/infra/pkg/di"
)

type DemoApp struct {
	repo  demo.IDemoRepo
	cache di.ICache
	*di.BaseComponentNode
}

var DemoAppData *DemoApp

func (b DemoApp) Build(c *di.Container) any {
	r, err := di.GetComponent[demo.IDemoRepo](c, repo.DemoRepoData.ComponentID())
	if err != nil {
		return nil
	}
	return &DemoApp{
		repo: r,
	}

}
func NewDemoApp() *DemoApp {
	DemoAppData = &DemoApp{
		BaseComponentNode: di.NewBaseComponentNode(di.NodeApplication),
	}
	return DemoAppData
}

// demo函数
func (s *DemoApp) DemoFunc(ctx context.Context, req *dto.DemoReq) (*dto.DemoRes, error) {
	return nil, nil
}
--------
package demo

import (
	"context"
	"eckert/domain/demo/dto"
)

type IDemoRepo interface {
	DemoFunc(ctx context.Context, req *dto.DemoReq) (*dto.DemoRes, error)
}
-----------
package aggregate

type Demo struct{}
------
package dto

import "eckert/infra/pkg/ehttp"

// demo机构体
type DemoReq struct {
	UserName string `json:"user_name"`
	UserId   string `json:"user_id"`
	*ehttp.Request
}

type DemoRes struct {
	UserName string `json:"user_name"`
	UserId   string `json:"user_id"`
	*ehttp.Response
}
--------
package service
type demo struct{}
-----

package repo

import (
	"eckert/infra/pkg/di"

	"gorm.io/gorm"
)

type DemoRepo struct {
	Db *gorm.DB
	*di.BaseComponentNode
}

var DemoRepoData *DemoRepo

func (b *DemoRepo) Build(c *di.Container) any {
	db := c.DB().GetDB().(*gorm.DB)

	return &DemoRepo{
		Db: db,
	}
}

func NewDemoRepo() *DemoRepo {
	DemoRepoData = &DemoRepo{
		BaseComponentNode: di.NewBaseComponentNode(di.NodeInfrastructure),
	}
	return DemoRepoData
}
------