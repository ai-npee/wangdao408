int i=1;                            //遍历序号的全局变量
ElemType PreNode(BiTree b,int k){
//本算法查找二叉树先序遍历序列中第 k 个结点的值
    if(b==NULL)                     //空结点，则返回特殊字符
        return '#';
    if(i==k)                        //相等，则当前结点即第 k 个结点
        return b->data;
    i++;                            //下一个结点
    ch=PreNode(b->lchild,k);         //左子树中递归寻找
    if(ch!='#')                     //在左子树中，则返回该值
        return ch;
    ch=PreNode(b->rchild,k);         //在右子树中递归寻找
    return ch;
}
