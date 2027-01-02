bool InitList(LinkList &L){              //带头结点的单链表初始化
    L=(LNode*)malloc(sizeof(LNode));     //创建头结点¤DSCodeFootMark«»
    L->next=NULL;                        //头结点之后暂无数据结点
    return true;
}
