typedef  enum{RED,WHITE,BLUE} color; //设置枚举数组
void Flag_Arrange(color a[],int n){
    int i=0,j=0,k=n-1;
    while(j<=k)
    switch(a[j]){//判断条块的颜色
        case  RED: Swap(a[i],a[j]);i++;j++;break;
        //红色，则和 i 交换
        case  WHITE: j++;break;
        case  BLUE: Swap(a[j],a[k]);k--;
        //蓝色，则和 k 交换
        //这里没有 j++语句，以防止交换后 a[j]仍为蓝色
    }
}
