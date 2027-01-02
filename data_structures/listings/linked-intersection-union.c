LinkList Union(LinkList &la,LinkList &lb){
    LNode *pa=la->next;           //设工作指针分别为 pa 和 pb
    LNode *pb=lb->next;
    LNode *u,*pc=la;              //结果表中当前合并结点的前驱指针 pc
    while(pa&&pb){
        if(pa->data==pb->data){  //交集并入结果表中
            pc->next=pa;          //A 中结点链接到结果表
            pc=pa;
            pa=pa->next;
            u=pb;                //B 中结点释放
            pb=pb->next;
            free(u);
        }
        else if(pa->data<pb->data){//若 A 中当前结点值小于 B 中当前结点值
            u=pa;
            pa=pa->next;          //后移指针
            free(u);             //释放 A 中当前结点
        }
        else{                    //若 B 中当前结点值小于 A 中当前结点值
            u=pb;
            pb=pb->next;          //后移指针
            free(u);             //释放 B 中当前结点
        }
    }//while 结束
    while(pa){                   //B 已遍历完，A 未完
        u=pa;
        pa=pa->next;
        free(u);                 //释放 A 中剩余结点
    }
    while(pb){                   //A 已遍历完，B 未完
        u=pb;
        pb=pb->next;
        free(u);                 //释放 B 中剩余结点
    }
    pc->next=NULL;               //置结果链表尾指针为 NULL
    free(lb);                    //释放 B 表的头结点
    return la;
}
