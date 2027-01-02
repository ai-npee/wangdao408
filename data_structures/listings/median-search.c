int M_Search(int A[],int B[],int n){
    int s1,d1,m1,s2,d2,m2;
    s1=0;d1=n-1;
    s2=0;d2=n-1;
    while(s1!=d1||s2!=d2){
        m1=(s1+d1)/2;
        m2=(s2+d2)/2;
        if(A[m1]==B[m2])
            return A[m1];         //满足条件¤bookcircled«1»
        if(A[m1]<B[m2]){          //满足条件¤bookcircled«2»
            if((s1+d1)%2==0){     //若元素个数为奇数
                s1=m1;            //舍弃 A 中间点以前的部分，且保留中间点
                d2=m2;            //舍弃 B 中间点以后的部分，且保留中间点
            }
            else{                 //元素个数为偶数
                s1=m1+1;          //舍弃 A 的前半部分
                d2=m2;            //舍弃 B 的后半部分
            }
        }
        else{                     //满足条件¤bookcircled«3»
            if((s1+d1)%2==0){     //若元素个数为奇数
                d1=m1;            //舍弃 A 中间点以后的部分，且保留中间点
                s2=m2;            //舍弃 B 中间点以前的部分，且保留中间点
            }
            else{                 //元素个数为偶数
                d1=m1;            //舍弃 A 的后半部分
                s2=m2+1;          //舍弃 B 的前半部分
            }
        }
    }
    return A[s1]<B[s2]? A[s1]:B[s2];
}
