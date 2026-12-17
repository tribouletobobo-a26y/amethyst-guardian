import br.com.amethystguardian.client.ArmorShapes;
import br.com.amethystguardian.client.ArmorShapes.*;
import java.awt.*; import java.awt.geom.*; import java.awt.image.BufferedImage; import java.util.*; import java.util.List;
public class Preview {
  static float[][] OFF = {{0,0,0},{0,0,0},{-5,2,0},{5,2,0},{-1.9f,12,0},{1.9f,12,0}};
  static float[][] BOX = { {-4,-8,-4,8,8,8},{-4,0,-2,8,12,4},{-3,-2,-2,4,12,4},{-1,-2,-2,4,12,4},{-2,0,-2,4,12,4},{-2,0,-2,4,12,4} };
  static int[] SK={0xE0B090,0x3A8FB7,0xE0B090,0xE0B090,0x3A3AA0,0x3A3AA0};
  public static void main(String[] a) throws Exception {
    int S=9, W=300, H=560;
    BufferedImage img = new BufferedImage(W*6, H*2, BufferedImage.TYPE_INT_RGB);
    Graphics2D g = img.createGraphics(); g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
    g.setColor(new Color(0x2a2a33)); g.fillRect(0,0,W*6,H*2);
    for (int set=0; set<3; set++) for (int view=0; view<2; view++) {
      List<float[]> polys = new ArrayList<>(); // x1..x4,y1..y4, depth, rgb
      List<Object[]> items = new ArrayList<>();
      // body
      for (int p=0;p<6;p++){ Cube c=null; float[] b=BOX[p];
        float[][] o={OFF[p]};
        Cube cc = null;
        for (Quad q: boxQuads(b,OFF[p],SK[p])) items.add(proj(q,view,OFF[p],0,true));
      }
      for (int slot=0; slot<4; slot++) for (Cube c: ArmorShapes.cubes(set,slot)) {
        for (Quad q: ArmorShapes.quads(c, 0)) items.add(proj(q,view,OFF[c.part],c.part,false));
      }
      items.sort((x,y)->Float.compare((float)y[1],(float)x[1]));
      int ox = (set*2+view)*W + W/2, oy = 330;
      for (Object[] it: items){ if((float)it[3]>0.02f) continue; float[] xy=(float[])it[0]; Path2D.Float pa=new Path2D.Float();
        for(int k=0;k<4;k++){ float X=ox+xy[k*2]*S, Y=oy+ (xy[k*2+1]-8)*S*1f -0; if(k==0)pa.moveTo(X,Y); else pa.lineTo(X,Y);} pa.closePath();
        g.setColor(new Color((int)it[2])); g.fill(pa); g.setColor(new Color(0,0,0,70)); g.draw(pa);}
    }
    javax.imageio.ImageIO.write(img,"png",new java.io.File("preview.png"));
  }
  static List<Quad> boxQuads(float[] b,float[] off,int col){
    Cube c = mk(b,col); return ArmorShapes.quads(c,0);
  }
  static Cube mk(float[] b,int col){ try{
    java.lang.reflect.Constructor<Cube> k=Cube.class.getDeclaredConstructor(int.class,float.class,float.class,float.class,float.class,float.class,float.class,int.class); k.setAccessible(true);
    return k.newInstance(0,b[0],b[1],b[2],b[3],b[4],b[5],col);}catch(Exception e){throw new RuntimeException(e);} }
  static Object[] proj(Quad q,int view,float[] off,int part,boolean skin){
    float[] xy=new float[8]; float depth=0;
    for(int k=0;k<4;k++){ float x=q.v[k*3]+off[0], y=q.v[k*3+1]+off[1], z=q.v[k*3+2]+off[2];
      if(view==0){xy[k*2]=x; depth+=z/4;} else {xy[k*2]=z; depth+=-x/4;}  // view0: from front (-z): far = +z ; view1: from side (+x side?)
      xy[k*2+1]=y; }
    int c=q.color; float s=q.shade;
    int r=(int)(((c>>16)&255)*s), gg=(int)(((c>>8)&255)*s), b=(int)((c&255)*s);
    if(q.glow){r=(c>>16)&255;gg=(c>>8)&255;b=c&255;}
    // facing filter: skip back faces for view
    float nz = view==0? q.nz : -q.nx; // visible if normal points toward viewer: view0 viewer at -z => nz<0 ; view1 viewer at -x => nx<0
    float facing = view==0 ? q.nz : q.nx;
    if (facing>0.02f) { depth = depth; }
    return new Object[]{xy, depth, (r<<16)|(gg<<8)|b, facing};
  }
}
