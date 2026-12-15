import android.os.*;
import android.hardware.input.InputManager;
import android.view.InputDevice;
import java.io.*;
import java.nio.channels.*;

public final class PocketRotation implements InputManager.InputDeviceListener {
    static final String DIR="/data/local/tmp/pocket-rotation/";
    static final File active=new File(DIR+"active");
    static Object inputs;
    static int[] ids() throws Exception {
        return (int[])inputs.getClass().getMethod("getInputDeviceIds").invoke(inputs);
    }
    static Handler handler;
    static FileLock lock;
    static final File stop=new File(DIR+"stop");
    static String run(String... argv) throws Exception {
        java.lang.Process p=new ProcessBuilder(argv).redirectErrorStream(true).start();
        BufferedReader r=new BufferedReader(new InputStreamReader(p.getInputStream()));
        String result=r.readLine();
        while(r.readLine()!=null) {}
        if(p.waitFor()!=0) throw new IOException(argv[0]);
        return result==null?"":result.trim();
    }
    static void log(String s){System.out.println(System.currentTimeMillis()+" "+s);}
    static boolean connected() throws Exception {
        for(int id:ids()){
            InputDevice d=(InputDevice)inputs.getClass().getMethod("getInputDevice",int.class).invoke(inputs,id);
            if(d!=null && d.getVendorId()==13623 && d.getProductId()==4374) return true;
        }
        return false;
    }
    static String previous="";
    static void release() throws Exception {
        if(!active.exists())return;
        run("wm","fixed-to-user-rotation","default");
        if(!"default".equals(run("wm","fixed-to-user-rotation")))throw new IOException("reset");
        if(!active.delete())throw new IOException("marker");
        previous="";log("restored default");
    }
    static void sync() {
        try {
            if(stop.exists()){
                release();
                stop.delete();
                log("stopped");
                System.exit(0);
            }
            boolean pad=connected();
            if(!pad){release();return;}
            String flag=run("settings","get","global","pocketos_x5");
            if(!"1".equals(flag)){release();return;}
            if(!active.exists()){
                if(!"default".equals(run("wm","fixed-to-user-rotation"))){log("foreign policy");return;}
                if(!active.createNewFile())return;
            }
            if(!"enabled".equals(run("wm","fixed-to-user-rotation")))
                run("wm","fixed-to-user-rotation","enabled");
            if(!"0".equals(run("settings","get","system","accelerometer_rotation")))
                run("settings","put","system","accelerometer_rotation","0");
            if(!"3".equals(run("settings","get","system","user_rotation")))
                run("settings","put","system","user_rotation","3");
            String mode=run("wm","fixed-to-user-rotation")+" "+run("wm","user-rotation");
            if(!mode.equals(previous))log("lock "+mode);
            previous=mode;
        }catch(Exception e){log("error "+e.getClass().getSimpleName());}
    }
    static final Runnable update=PocketRotation::sync;
    static final Runnable late=PocketRotation::sync;
    static void event(){
        handler.removeCallbacks(update);handler.removeCallbacks(late);
        handler.postDelayed(update,300);handler.postDelayed(late,2200);
    }
    public void onInputDeviceAdded(int id){event();}
    public void onInputDeviceRemoved(int id){event();}
    public void onInputDeviceChanged(int id){event();}
    public static void main(String[] args)throws Exception{
        Looper.prepareMainLooper();
        handler=new Handler(Looper.getMainLooper());
        inputs=Class.forName("android.hardware.input.InputManagerGlobal").getMethod("getInstance").invoke(null);
        if(args.length>0 && args[0].equals("probe")){
            log("input devices="+ids().length+" x5="+connected());return;
        }
        lock=new RandomAccessFile(DIR+"lock","rw").getChannel().tryLock();
        if(lock==null)throw new IOException("already running");
        if(args.length>0){if(args[0].equals("release"))release();return;}
        inputs.getClass().getMethod("registerInputDeviceListener",InputManager.InputDeviceListener.class,Handler.class).invoke(inputs,new PocketRotation(),handler);
        log("listening x5="+connected());
        event();
        handler.postDelayed(new Runnable(){
            public void run(){
                sync();
                handler.postDelayed(this,15000);
            }
        },15000);
        Looper.loop();
    }
}
