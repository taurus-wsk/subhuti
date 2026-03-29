package algorithm

import (
	"bufio"
	"fmt"
	"io"
	"os"
	"strconv"
)

const (
	// 缓冲区大小设置为1MB
	bufferSize = 1024 * 1024
	// 每次读取的行数，可根据实际情况调整
	linesPerChunk = 1000
)

// 分块读取并排序文件
func sortLargeFile(inputFile string) ([]string, error) {
	file, err := os.Open(inputFile)
	if err != nil {
		return nil, fmt.Errorf("打开输入文件失败: %w", err)
	}
	defer file.Close()

	var tempFiles []string
	scanner := bufio.NewScanner(file)
	scanner.Buffer(make([]byte, bufferSize), bufferSize)

	for {
		// 读取一块数据并解析为数字
		var nums []int
		for i := 0; i < linesPerChunk; i++ {
			if !scanner.Scan() {
				break
			}
			line := scanner.Text()
			if line == "" {
				continue
			}
			num, err := strconv.Atoi(line)
			if err != nil {
				fmt.Printf("警告: 跳过无效数字 '%s'\n", line)
				continue
			}
			nums = append(nums, num)
		}

		if len(nums) == 0 {
			break
		}

		// 排序当前块
		mergeSort(nums)

		// 创建临时文件
		tempFile, err := os.CreateTemp("", "sorted_chunk_")
		if err != nil {
			return nil, fmt.Errorf("创建临时文件失败: %w", err)
		}
		tempFiles = append(tempFiles, tempFile.Name())

		writer := bufio.NewWriter(tempFile)
		for _, num := range nums {
			_, err = writer.WriteString(strconv.Itoa(num) + "\n")
			if err != nil {
				tempFile.Close()
				os.Remove(tempFile.Name())
				return nil, fmt.Errorf("写入临时文件失败: %w", err)
			}
		}
		writer.Flush()
		tempFile.Close()

		// 如果已到达文件末尾，退出循环
		if !scanner.Scan() {
			if err := scanner.Err(); err != nil {
				return nil, fmt.Errorf("读取输入文件时出错: %w", err)
			}
			break
		}

		// 回退一步，确保下次循环从正确位置开始
		// 这里使用一个小技巧：创建一个新的Scanner从当前位置继续
		pos, err := file.Seek(0, io.SeekCurrent)
		if err != nil {
			return nil, fmt.Errorf("获取文件位置失败: %w", err)
		}

		// 调整scanner位置
		scanner = bufio.NewScanner(file)
		scanner.Buffer(make([]byte, bufferSize), bufferSize)
		_, err = file.Seek(pos, io.SeekStart)
		if err != nil {
			return nil, fmt.Errorf("设置文件位置失败: %w", err)
		}
	}

	if err := scanner.Err(); err != nil {
		return nil, fmt.Errorf("读取输入文件时出错: %w", err)
	}

	return tempFiles, nil
}

// 归并排序算法
func mergeSort(nums []int) {
	if len(nums) <= 1 {
		return
	}

	mid := len(nums) / 2
	mergeSort(nums[:mid])
	mergeSort(nums[mid:])
	merge(nums, nums[:mid], nums[mid:])
}

// 合并两个已排序切片
func merge(dst, left, right []int) {
	i, j := 0, 0
	for i < len(left) && j < len(right) {
		if left[i] <= right[j] {
			dst[i+j] = left[i]
			i++
		} else {
			dst[i+j] = right[j]
			j++
		}
	}

	for i < len(left) {
		dst[i+j] = left[i]
		i++
	}

	for j < len(right) {
		dst[i+j] = right[j]
		j++
	}
}

// 多路归并临时文件
func mergeTempFiles(tempFiles []string, outputFile string) error {
	// 打开所有临时文件
	files := make([]*os.File, len(tempFiles))
	for i, path := range tempFiles {
		file, err := os.Open(path)
		if err != nil {
			// 关闭已打开的文件
			for j := 0; j < i; j++ {
				files[j].Close()
			}
			return fmt.Errorf("打开临时文件 %s 失败: %w", path, err)
		}
		files[i] = file
	}
	defer func() {
		for _, file := range files {
			file.Close()
			os.Remove(file.Name())
		}
	}()

	// 创建输出文件
	output, err := os.Create(outputFile)
	if err != nil {
		for _, file := range files {
			file.Close()
		}
		return fmt.Errorf("创建输出文件失败: %w", err)
	}
	defer output.Close()

	// 为每个文件创建Scanner
	scanners := make([]*bufio.Scanner, len(tempFiles))
	for i, file := range files {
		scanners[i] = bufio.NewScanner(file)
		scanners[i].Buffer(make([]byte, bufferSize), bufferSize)
	}

	// 读取每个文件的第一行
	lines := make([]string, len(tempFiles))
	numbers := make([]int, len(tempFiles))
	hasData := make([]bool, len(tempFiles))

	for i, scanner := range scanners {
		if scanner.Scan() {
			lines[i] = scanner.Text()
			numbers[i], err = strconv.Atoi(lines[i])
			if err != nil {
				return fmt.Errorf("解析临时文件 %s 中的数字失败: %w", tempFiles[i], err)
			}
			hasData[i] = true
		} else {
			hasData[i] = false
		}
	}

	writer := bufio.NewWriter(output)
	defer writer.Flush()

	// 归并循环
	for true {
		// 找到最小的数字
		minIdx := -1
		for i, has := range hasData {
			if has {
				minIdx = i
				break
			}
		}

		if minIdx == -1 {
			break // 所有文件都已读完
		}

		for i, has := range hasData {
			if has && numbers[i] < numbers[minIdx] {
				minIdx = i
			}
		}

		// 写入最小数字
		_, err = writer.WriteString(lines[minIdx] + "\n")
		if err != nil {
			return fmt.Errorf("写入输出文件失败: %w", err)
		}

		// 读取下一行
		scanner := scanners[minIdx]
		if scanner.Scan() {
			lines[minIdx] = scanner.Text()
			numbers[minIdx], err = strconv.Atoi(lines[minIdx])
			if err != nil {
				return fmt.Errorf("解析临时文件 %s 中的数字失败: %w", tempFiles[minIdx], err)
			}
		} else {
			hasData[minIdx] = false
		}
	}

	return nil
}

// 主函数：处理两个大文件的归并排序
func processLargeFiles(file1, file2, output string) error {
	// 排序第一个文件
	tempFiles1, err := sortLargeFile(file1)
	if err != nil {
		return err
	}
	defer func() {
		for _, file := range tempFiles1 {
			os.Remove(file)
		}
	}()

	// 排序第二个文件
	tempFiles2, err := sortLargeFile(file2)
	if err != nil {
		return err
	}
	defer func() {
		for _, file := range tempFiles2 {
			os.Remove(file)
		}
	}()

	// 合并所有临时文件
	allTempFiles := append(tempFiles1, tempFiles2...)
	return mergeTempFiles(allTempFiles, output)
}

func main() {
	if len(os.Args) != 4 {
		fmt.Println("用法: go run program.go <文件1> <文件2> <输出文件>")
		os.Exit(1)
	}

	file1, file2, output := os.Args[1], os.Args[2], os.Args[3]
	if err := processLargeFiles(file1, file2, output); err != nil {
		fmt.Fprintf(os.Stderr, "错误: %v\n", err)
		os.Exit(1)
	}

	fmt.Println("排序完成，结果已写入", output)
}
