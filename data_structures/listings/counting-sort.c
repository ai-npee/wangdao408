void CountSort(ElemType A[],ElemType B[],int n,int k){
    int i,C[k];
    for(i=0;i<k;i++)
        C[i]=0;                     //初始化计数数组
    for(i=0;i<n;i++)                 //遍历输入数组，统计每个元素出现的次数
        C[A[i]]=C[A[i]]+1;          //C[A[i]]保存的是等于 A[i]的元素个数
    for(i=1;i<k;i++)
        C[i]=C[i]+C[i-1];           //C[x]保存的是小于或等于 x 的元素总数
    for(i=n-1;i>=0;i--){             //从后往前遍历输入数组
        B[C[A[i]]-1]=A[i];          //将元素 A[i]放置到输出数组 B[]的正确位置
        C[A[i]]=C[A[i]]-1;          //更新计数数组，确保相同元素的相对顺序
    }
}
