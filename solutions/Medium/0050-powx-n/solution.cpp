class Solution {
public:
    double myPow(double x, int n) {
        if (n == 0) return 1.0;
        long long binform=n;
        if(n<0){
            binform=-binform;
        }
        double ans=1;
        while(binform>0){
            if(binform%2==1){
                ans*=x;
                }
                x*=x;
                binform/=2;
        }
        if(n<0) return 1/ans;
        return ans;
    }
};