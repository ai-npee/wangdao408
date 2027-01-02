LinkedList head, pre=NULL;             //全局变量
LinkedList InOrder(BiTree bt){
    if(bt){
        InOrder(bt->lchild);          //中序遍历左子树
        if(bt->lchild==NULL&&bt->rchild==NULL) //叶结点
            if(pre==NULL){
                head=bt;
                pre=bt;
            }                         //处理第一个叶结点
            else{
                pre->rchild=bt;
                pre=bt;
            }                         //将叶结点链入链表
        InOrder(bt->rchild);          //中序遍历右子树
        pre->rchild=NULL;             //设置链表尾
    }
    return head;
}
