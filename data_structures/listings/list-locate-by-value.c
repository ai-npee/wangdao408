LNode *LocateElem(LinkList L,ElemType e){
    LNode *p=L->next;
    while(p!=NULL&&p->data!=e) //从第一个结点开始查找数据域为 e 的结点
        p=p->next;
    return p;                 //找到后返回该结点指针，否则返回 NULL
}
