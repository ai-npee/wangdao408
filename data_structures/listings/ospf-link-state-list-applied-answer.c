typedef struct{
unsigned int ID, IP;
}LinkNode;             //Link 的结构
typedef struct{
unsigned int Prefix, Mask;
}NetNode;              //Net 的结构
typedef struct Node{
int Flag;              //Flag=1 为 Link;Flag=2 为 Net
union{
    LinkNode Lnode;
    NetNode Nnode
}LinkORNet;
Unsigned int Metric;
struct Node *next;
}ArcNode;              //弧结点
typedef struct hNode{
unsigned int RouterID;
ArcNode *LN_link;
Struct hNode *next;
}HNODE;                //表头结点
