package algorithm
func QuickSort(arr []int) []int {
	if len(arr) <= 1 {
		return arr // 基本情况：长度为0或1的数组已经有序
	}
	
	// 选择基准元素（这里选择第一个元素）
	pivot := arr[0]
	
	// 分割数组：小于基准的放在左边，大于基准的放在右边
	var left, right []int
	for _, num := range arr[1:] {
		if num <= pivot {
			left = append(left, num)
		} else {
			right = append(right, num)
		}
	}
	
	// 递归排序左右两部分并合并结果
	return append(append(QuickSort(left), pivot), QuickSort(right)...)
}

func QuickSortStack(arr []int) []int {
    if len(arr) <= 1 {
        return arr
    }
    
    stack := [][]int{{0, len(arr) - 1}}
    
    for len(stack) > 0 {
        top := stack[len(stack)-1]
        stack = stack[:len(stack)-1]
        low, high := top[0], top[1]
        
        if low < high {
            pivotIndex := partition(arr, low, high)
            stack = append(stack, []int{pivotIndex + 1, high})
            stack = append(stack, []int{low, pivotIndex - 1})
        }
    }
    
    return arr
}

func partition(arr []int, low, high int) int {
    pivot := arr[high]
    i := low - 1
    
    for j := low; j < high; j++ {
        if arr[j] <= pivot {
            i++
            arr[i], arr[j] = arr[j], arr[i]
        }
    }
    
    arr[i+1], arr[high] = arr[high], arr[i+1]
    return i + 1
}
