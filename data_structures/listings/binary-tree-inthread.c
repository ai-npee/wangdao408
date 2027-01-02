void InThread(ThreadTree &p,ThreadTree &pre){
    if(p!=NULL){
        InThread(p->lchild,pre);     //递归，线索化左子树
        if(p->lchild==NULL){         //当前结点的左子树为空
            p->lchild=pre;           //建立当前结点的前驱线索
            p->ltag=1;
        }
        if(pre!=NULL&&pre->rchild==NULL){//前驱结点非空且其右子树为空
            pre->rchild=p;           //建立前驱结点的后继线索
            pre->rtag=1;
        }
        pre=p;                       //标记当前结点成为刚刚访问过的结点
        InThread(p->rchild,pre);     //递归，线索化右子树
    }
}
