void selectSort(LinkedList& L){
//对不带表头结点的单链表 L 执行简单选择排序
    LinkNode *h=L,*p,*q,*r,*s;
    L=NULL;
    while(h!=NULL){                         //持续扫描原链表
        p=s=h;q=r=NULL;
        //指针 s 和 r 记忆最大结点和其前驱；p 为工作指针，q 为其前驱
        while(p!=NULL){                     //扫描原链表寻找最大结点 s
            if(p->data>s->data){s=p;r=q;}   //找到更大的，记忆它和它的前驱
            q=p;p=p->link;                  //继续寻找
        }
        if(s==h)
            h=h->link;                      //最大结点在原链表前端
        else
            r->link=s->link;                //最大结点在原链表表内
        s->link=L;L=s;                      //结点 s 插入结果链前端
    }
}
