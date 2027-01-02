typedef struct{
    BiTree t;
    int tag; //tag=0 表示左孩子已被访问，tag=1 表示右孩子已被访问
}stack;
stack s[],s1[];                       //栈，容量足够大
BiTree Ancestor(BiTree ROOT,BiTNode *p,BiTNode *q){
//本算法求二叉树中 p 和 q 指向结点的最近公共结点
    top=0;bt=ROOT;
    while(bt!=NULL||top>0){
        while(bt!=NULL){
            s[++top].t=bt;
            s[top].tag=0;
            bt=bt->lchild;
        }                             //沿左分支向下
        while(top!=0&&s[top].tag==1){
        //假定 p 在 q 的左侧，遇到 p 时，栈中元素均为 p 的祖先
            if(s[top].t==p){
                for(i=1;i<=top;i++)
                    s1[i]=s[i];
                top1=top;
            }                         //将栈 s 的元素转入辅助栈 s1 保存
            if(s[top].t==q)           //找到 q 结点
                for(i=top;i>0;i--){//将栈中元素的树结点到 s1 中去匹配
                    for(j=top1;j>0;j--)
                        if(s1[j].t==s[i].t)
                            return s[i].t; //p 和 q 的最近公共祖先已找到
                }
                top--;               //退栈
        } //while
        if(top!=0){
            s[top].tag=1;
            bt=s[top].t->rchild;
        }                             //沿右分支向下遍历
    } //while
    return NULL;                      //p 和 q 无公共祖先
}
