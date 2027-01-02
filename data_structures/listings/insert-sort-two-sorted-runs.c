void Insert_Sort(ElemType A[],int m,int n){
    int i,j;
    for(i=m+1;i<=m+n;i++){         //依次将 A[m+1…m+n]插入有序表
        A[0]=A[i];                //复制为哨兵
        for(j=i-1;A[j]>A[0];j--)   //从后往前插入
            A[j+1]=A[j];          //元素后移
        A[j+1]=A[0];               //插入
    }
}
