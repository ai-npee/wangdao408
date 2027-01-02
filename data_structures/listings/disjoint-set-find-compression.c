int Find(int S[],int x){
    int root=x;
    while(S[root]>=0)                    //循环找到根
        root=S[root];
    while(x!=root){                     //压缩路径
        int t=S[x];                     //t 指向 x 的父结点
        S[x]=root;                      //x 直接挂到根结点下面
        x=t;
    }
    return root;                        //返回根结点编号
}
