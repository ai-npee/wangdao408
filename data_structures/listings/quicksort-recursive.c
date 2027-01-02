void QuickSort(ElemType A[],int low,int high){
    if(low<high){                          //递归跳出的条件
    //Partition()就是划分操作，将表 A[low···high]划分为满足上述条件的两个子表
        int pivotpos=Partition(A,low,high); //划分
        QuickSort(A,low,pivotpos-1);//依次对两个子表进行递归排序
        QuickSort(A,pivotpos+1,high);
    }
}
