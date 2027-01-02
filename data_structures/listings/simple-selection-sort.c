void SelectSort(ElemType A[],int n){
    for(int i=0;i<n-1;i++){              //共进行 n-1 趟
        int min=i;                      //记录最小元素位置
        for(int j=i+1;j<n;j++)          //在 A[i…n-1]中选择最小元素
            if(A[j]<A[min]) min=j;      //更新最小元素位置
        if(min!=i) swap(A[i],A[min]);   //swap()函数共移动元素 3 次
    }
}
