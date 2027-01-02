DLinkList Locate(DLinkList &L,ElemType x){
    DNode *p=L->next,*q;     //p 为工作指针，q 为 p 的前驱，用于查找插入位置
    while(p&&p->data!=x)
        p=p->next;            //查找值为 x 的结点
    if(!p)
        exit(0);             //不存在值为 x 的结点
    else{
        p->freq++;           //令元素值为 x 的结点的 freq 域加 1
        if(p->pre==L||p->pre->freq>p->freq)
            return p;        //p 是链表首结点，或 freq 值小于前驱
        if(p->next!=NULL) p->next->pre=p->pre;
        p->pre->next=p->next; //将 p 结点从链表上摘下
        q=p->pre;            //以下查找 p 结点的插入位置
        while(q!=L&&q->freq<=p->freq)
            q=q->pre;
        p->next=q->next;
        if(q->next!=NULL) q->next->pre=p; //将 p 结点排在同频率的第一个
        p->pre=q;
        q->next=p;
    }
    return p;                //返回值为 x 的结点的指针
}
