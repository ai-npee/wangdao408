int kth_elem(int a[],int low,int high,int k){
    int pivot=a[low];
    int low_temp=low;       //由于下面会修改 low 与 high，在递归时又要用到它们
    int high_temp=high;
    while(low<high){
        while(low<high&&a[high]>=pivot)
            --high;
        a[low]=a[high];
        while(low<high&&a[low]<=pivot)
            ++low;
        a[high]=a[low];
    }
    a[low]=pivot;
    //上面为快速排序中的划分算法
    //以下是本算法思想中所述的内容
    if(low==k)             //由于与 k 相同，直接返回 pivot 元素
        return  a[low];
    else if(low>k)         //在前一部分表中递归寻找
        return  kth_elem(a,low_temp,low-1,k);
    else                   //在后一部分表中递归寻找
        return  kth_elem(a,low+1,high_temp,k);
}
