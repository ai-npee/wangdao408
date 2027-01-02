KeyType MinKey(BSTNode *bt){
  while(bt->lchild!=NULL)
      bt=bt->lchild;
  return bt->data;
}
KeyType MaxKey(BSTNode *bt){
//求出二叉排序树中最大关键字结点
  while(bt->rchild!=NULL)
      bt=bt->rchild;
  return bt->data;
}
