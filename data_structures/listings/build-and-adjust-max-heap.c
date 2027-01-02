void BuildMaxHeap(ElemType A[],int len){
    for(int i=len/2;i>0;i--)     //从最后一个分支结点到根结点
        HeapAdjust(A,i,len);     //反复调整子树
}
void HeapAdjust(ElemType A[],int k,int len){
//对以 k 为根的子树进行调整
    A[0]=A[k];                   //A[0]暂存子树的根结点
    for(int i=2*k;i<=len;i*=2){ //沿关键字较大的子结点向下筛选
        if(i<len&&A[i]<A[i+1])
            i++;                //取关键字较大的子结点的下标
        if(A[0]>=A[i])  break;   //筛选结束
        else{
            A[k]=A[i];           //将较大结点上移
            k=i;                 //修改 k 值，以便继续向下筛选
        }
    }
    A[k]=A[0];                   //被筛选结点的值放入最终位置
}
