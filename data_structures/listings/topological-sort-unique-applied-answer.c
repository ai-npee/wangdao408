int uniquely(MGraph G){//判定有向图是否存在唯一的拓扑序列
    int *degree,i,j,count=0,in0=-1,prev_in0;
    degree=(int*)malloc(G.numVertices*sizeof(int));
    for(j=0;j<G.numVertices;j++){//计算各顶点的入度
        degree[j]=0;
        for(i=0;i<G.numVertices;i++)
            degree[j]+=G.Edge[i][j];
        if(degree[j]==0){
            if(in0==-1) in0=j;         //入度为 0 的顶点
            else in0=-2;              //有多个入度为 0 的顶点
        }
    }
    while(in0>=0){
        count++;
        prev_in0=in0;
        in0=-1;
        for(j=0;j<G.numVertices;j++)
            if(G.Edge[prev_in0][j]>0){
                if(--degree[j]==0){   //邻接点入度值减 1
                    if(in0==-1) in0=j; //入度为 0 的顶点
                    else in0=-2;       //有多个入度为 0 的顶点
                }
            }
    }
    free(degree);
    if(count==G.numVertices) return 1;
    else return 0;
}
