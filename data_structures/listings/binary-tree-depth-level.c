int Btdepth(BiTree T){
//采用层次遍历的非递归方法求解二叉树的高度
    if(!T)
        return 0;                  //树空，高度为 0
    int front=-1,rear=-1;
    int last=0,level=0;            //last 指向当前层的最右结点
    BiTree Q[MaxSize];              //设置队列 Q，元素是二叉树结点指针且容量足够
    Q[++rear]=T;                   //将根结点入队
    BiTree p;
    while(front<rear){             //队不空，则循环
        p=Q[++front];              //队列元素出队，即正在访问的结点
        if(p->lchild)
            Q[++rear]=p->lchild;//左孩子入队
        if(p->rchild)
            Q[++rear]=p->rchild;//右孩子入队
        if(front==last){           //处理该层的最右结点
            level++;               //层数增 1
            last=rear;             //last 指向下层
        }
    }
    return level;
}
