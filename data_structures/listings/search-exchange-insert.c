void SearchExchangeInsert(ElemType A[],ElemType x){
    int low=0,high=n-1,mid;       //low 和 high 指向顺序表下界和上界的下标
    while(low<=high){
        mid=(low+high)/2;                       //找中间位置
        if(A[mid]==x) break;                    //找到 x，退出 while 循环
        else if(A[mid]<x) low=mid+1;//到中点 mid 的右半部去查
        else high=mid-1;                        //到中点 mid 的左半部去查
    }    //下面两个 if 语句只会执行一个
    if(A[mid]==x&&mid!=n-1){        //若最后一个元素与 x 相等，则不存在与其后
                                   继交换的操作
        t=A[mid]; A[mid]=A[mid+1]; A[mid+1]=t;
    }
    if(low>high){                       //查找失败，插入数据元素 x
        for(i=n-1;i>high;i--) A[i+1]=A[i]; //后移元素
        A[i+1]=x;                       //插入 x
    }                                   //结束插入
}
