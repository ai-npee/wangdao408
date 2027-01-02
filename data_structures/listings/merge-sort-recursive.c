void MergeSort(ElemType A[],int low,int high){
    if(low<high){
        int mid=(low+high)/2;         //从中间划分两个子序列
        MergeSort(A,low,mid);         //对左侧子序列进行递归排序
        MergeSort(A,mid+1,high);      //对右侧子序列进行递归排序
        Merge(A,low,mid,high);        //归并
    }
}
