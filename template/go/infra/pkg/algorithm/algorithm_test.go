package algorithm

import "testing"

// TestQuickSort 测试快速排序函数
func TestQuickSort(t *testing.T) {
	list1 := []int{5, 2, 9, 1, 5, 6}
	res := QuickSort(list1)
	t.Log(res)
}
