int PairSum(LinkList L){
    LNode *fast=L->next,*slow=L;//利用快慢双指针找到链表的中间点
    while(fast!=NULL&&fast->next!=NULL){
        fast=fast->next->next;   //快指针每次走两步
        slow=slow->next;        //慢指针每次走一步
    }
    LNode *newHead=NULL,*p=slow->next,*tmp;
    while(p!=NULL){              //反转链表后一半部分的元素，采用头插法
        tmp=p->next;            //p 指向当前待插入结点，令 tmp 指向其下一结点
        p->next=newHead;        //将 p 所指结点插入到新链表的首结点之前
        newHead=p;              //newHead 指向刚才新插入的结点，作为新的首结点
        p=tmp;                  //当前待处理结点变为下一结点
    }
    int mx=0; p=L;
    LNode *q=newHead;
    while(q!=NULL){             //用 p 和 q 分别遍历两个链表
        if((p->data+q->data)>mx) //用 mx 记录最大值
            mx=p->data+q->data;
        p=p->next;
        q=q->next;
    }
    return mx;
}
