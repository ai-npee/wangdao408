bool QueueEmpty(LinkQueue Q){
    if(Q.front==Q.rear)           //判空条件
        return true;
    else
        return false;
}
