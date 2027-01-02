void move(ElemType A[],int len){
//对表 A 按奇偶进行一趟划分
    int i=0,j=len-1;    //i 表示左端偶数元素的下标；j 表示右端奇数元素的下标
    while(i<j){
        while(i<j&&A[i]%2!=0) i++;  //从前往后找到一个偶数元素
        while(i<j&&A[j]%2!=1) j--;  //从后往前找到一个奇数元素
        if (i<j){
            Swap(A[i],A[j]);       //交换这两个元素
            i++; j--;
        }
    }
}
