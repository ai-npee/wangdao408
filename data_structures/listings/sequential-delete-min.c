bool Del_Min(SqList &L,ElemType &value){
//删除顺序表 L 中最小值元素结点，并通过引用型参数 value 返回其值
//若删除成功，则返回 true；否则返回 false
    if(L.length==0)
        return false;                //表空，中止操作返回
    value=L.data[0];
    int pos=0;                       //假定 0 号元素的值最小
    for(int i=1;i<L.length;i++)      //循环，寻找具有最小值的元素
        if(L.data[i]<value){         //让 value 记忆当前具有最小值的元素
            value=L.data[i];
            pos=i;
        }
    L.data[pos]=L.data[L.length-1]; //空出的位置由最后一个元素填补
    L.length--;
    return true;                     //此时，value 为最小值
}
