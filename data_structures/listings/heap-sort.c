void HeapSort(ElemType A[],int len){
    BuildMaxHeap(A,len);        //初始建堆
    for(int i=len;i>1;i--){     //执行 n-1 趟排序
        Swap(A[i],A[1]);        //输出堆顶元素（与堆底元素交换）
        HeapAdjust(A,1,i-1);    //把剩余 i-1 个元素重新整理为堆
    }
}
