BSTNode *Search_Small(BSTNode*t,int k){
//在以 t 为根的子树上寻找第 k 小的元素，返回其所在结点的指针。k 从 11 开始计算
//在树结点中增加一个 count 数据成员，存储以该结点为根的子树的结点个数
    if(k<1||k>t->count) return NULL;
    if(t->lchild==NULL){
        if(k==1) return t;
        else return Search_Small(t->rchild,k-1);
    }
    else{
        if(t->lchild->count==k-1) return t;
        if(t->lchild->count>k-1) return Search Small(t->lchild,k);
        if(t->lchild->count<k-1)
            return Search_Small(t->rchild, k-(t->lchild->count+1));
    }
}
