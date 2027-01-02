bool DeQueue(SqQueue &Q,ElemType &x){
    if(Q.rear==Q.front)           //队空则报错
        return false;
    x=Q.data[Q.front];
    Q.front=(Q.front+1)%MaxSize;    //队首指针加 1 取模
    return true;
}
