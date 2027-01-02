void OutPut(BSTNode *bt,KeyType k)
{//本算法从大到小输出二叉排序树中所有值不小于 k 的关键字
  if(bt==NULL)
      return;
  if(bt->rchild!=NULL)
      OutPut(bt->rchild,k);       //递归输出右子树结点
  if(bt->data>=k)
      printf("%d",bt->data);      //只输出大于或等于 k 的结点值
  if(bt->lchild!=NULL)
      OutPut(bt->lchild,k);       //递归输出左子树的结点
}
