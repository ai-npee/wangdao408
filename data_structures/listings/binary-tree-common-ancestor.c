ElemType Comm_Ancestor(SqTree T,int i,int j){
//本算法在二叉树中查找结点 i 和结点 j 的最近公共祖先结点
    if(T[i]!='#'&&T[j]!='#'){       //结点存在
        while(i!=j){               //两个编号不同时循环
            if(i>j)
                i=i/2;             //向上找 i 的祖先
            else
                j=j/2;             //向上找 j 的祖先
        }
        return T[i];
    }
}
