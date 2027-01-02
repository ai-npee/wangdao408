void Judge_AVL(BiTree bt,int &balance,int &h){
  int bl=0,br=0,hl=0,hr=0;           //左右子树的平衡标记和高度
  if(bt==NULL){                      //空树，高度为 0
      h=0;
      balance=1;
  }
  else if(bt->lchild==NULL&&bt->rchild==NULL){//仅有根结点，则高度为 1
      h=1;
      balance=1;
  }
  else{
      Judge_AVL(bt->lchild,bl,hl);  //递归判断左子树
      Judge_AVL(bt->rchild,br,hr);  //递归判断右子树
      h=(hl>hr?hl:hr)+1;
      if(abs(hl-hr)<2)   //若子树高度差的绝对值<2, 则看左右子树是否都平衡
          balance=bl&&br; //&&为逻辑与，即左右子树都平衡时，二叉树平衡
      else
          balance=0;
  }
}
