bool visited[MAX_VERTEX_NUM];          //访问标记数组
void DFSTraverse(Graph G){
    for(v=0;v<G.vexnum;++v)
        visited[v]=FALSE;              //初始化访问标记数组
    time=0;
    for(v=0;v<G.vexnum;++v)            //本代码从 v=0 开始遍历
        if(!visited[v]) DFS(G,v);
}
void DFS(Graph G,int v){
    visited[v]=TRUE;
    visit(v);
    for(w=FirstNeighbor(G,v);w>=0;w=NextNeighbor(G,v,w))
        if(!visited[w]){               //w 为 v 的尚未访问的邻接点
            DFS(G,w);
        }
    time=time+1;finishTime[v]=time;
}
