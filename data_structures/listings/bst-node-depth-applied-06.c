int level(BiTree bt,BSTNode *p){
  int n=0;                       //统计查找次数
  BiTree t=bt;
  if(bt!=NULL){
      n++;
      while(t->data!=p->data){
          if(p->data<t->data)    //在左子树中查找
              t=t->lchild;
          else                   //在右子树中查找
              t=t->rchild;
          n++;                   //层次加 1
      }
  }
  return n;
}
