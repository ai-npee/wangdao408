typedef struct{
    BiTree data[MaxSize];             //保存队列中的结点指针
    int level[MaxSize];               //保存 data 中相同下标结点的层次
    int front,rear;
}Qu;
int BTWidth(BiTree b){
    BiTree p;
    int k,max,i,n;
    Qu.front=Qu.rear=-1;              //队列为空
    Qu.rear++;
    Qu.data[Qu.rear]=b;               //根结点指针入队
    Qu.level[Qu.rear]=1;              //根结点层次为 1
    while(Qu.front<Qu.rear){
        Qu.front++;                   //出队
        p=Qu.data[Qu.front];          //出队结点
        k=Qu.level[Qu.front];         //出队结点的层次
        if(p->lchild!=NULL){          //左孩子入队
            Qu.rear++;
            Qu.data[Qu.rear]=p->lchild;
            Qu.level[Qu.rear]=k+1;
        }
        if(p->rchild!=NULL){          //右孩子入队
            Qu.rear++;
            Qu.data[Qu.rear]=p->rchild;
            Qu.level[Qu.rear]=k+1;
        }
    }//while
    max=0;i=0;                        //max 保存同一层最多的结点数
    k=1;                             //k 表示从第一层开始查找
    while(i<=Qu.rear){                //i 扫描队中所有元素
        n=0;                         //n 统计第 k 层的结点数
        while(i<=Qu.rear&&Qu.level[i]==k){
            n++;
            i++;
        }
        k=Qu.level[i];
        if(n>max)  max=n;             //保存最大的 n
    }
    return max;
}
