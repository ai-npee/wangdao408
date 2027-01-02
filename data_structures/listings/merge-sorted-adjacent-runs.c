ElemType *B=(ElemType *)malloc((n+1)*sizeof(ElemType)); //辅助数组 B
void Merge(ElemType A[],int low,int mid,int high){
//表 A 的两段 A[low…mid] 和 A[mid+1…high]各自有序，将它们合并成一个有序表
    int i,j,k;
    for(k=low;k<=high;k++)
        B[k]=A[k];                    //将 A 中所有元素复制到 B 中
    for(i=low,j=mid+1,k=i;i<=mid&&j<=high;k++){
        if(B[i]<=B[j])                //比较 B 的两个段中的元素
            A[k]=B[i++];              //将较小值复制到 A 中
        else
            A[k]=B[j++];
    }
    while(i<=mid)   A[k++]=B[i++];  //若第一个表未检测完，复制
    while(j<=high)  A[k++]=B[j++];  //若第二个表未检测完，复制
}
